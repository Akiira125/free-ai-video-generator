"""Prepare the first scenes of the Franklin documentary for MoneyPrinterTurbo."""
import argparse
from io import BytesIO
import json
from pathlib import Path
import subprocess

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps
import soundfile as sf

from kokoro_narration import SAMPLE_RATE, KokoroNarrator

SIZE = (1920, 1080)
FPS = 30
SAMPLES_PER_FRAME = SAMPLE_RATE // FPS
VOICE = "af_heart"
FONT_ROOT = Path("/usr/share/fonts/truetype/dejavu")


def ffmpeg(*args):
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", *map(str, args)], check=True)


def compose(asset, label, title):
    fit = ImageOps.fit(asset, SIZE)
    blurred = fit.filter(ImageFilter.GaussianBlur(52))
    canvas = Image.blend(blurred, Image.new("RGB", SIZE, "#0b151d"), 0.80)
    art = ImageOps.contain(asset, (1450, 920), Image.Resampling.LANCZOS)
    x = (SIZE[0] - art.width) // 2
    y = (SIZE[1] - art.height) // 2 - 22
    draw = ImageDraw.Draw(canvas)
    draw.rectangle((x - 3, y - 3, x + art.width + 2, y + art.height + 2), fill="#a89a7c")
    canvas.paste(art, (x, y))
    font = ImageFont.truetype(str(FONT_ROOT / "DejaVuSans.ttf"), 24)
    draw.text((960, 1030), label, font=font, anchor="ms", fill="#f3e6cf",
              stroke_width=2, stroke_fill="#0b151d")
    if title:
        font = ImageFont.truetype(str(FONT_ROOT / "DejaVuSerif.ttf"), 58)
        draw.text((75, 120), "The Franklin\nExpedition", font=font, spacing=12,
                  fill="#f3e6cf", stroke_width=2, stroke_fill="#0b151d")
    return canvas


def load_image(url):
    data = subprocess.check_output([
        "curl", "--fail", "--silent", "--show-error", "--location",
        "--retry", "3", "--connect-timeout", "15", "--max-time", "75",
        "--user-agent", "AI-Video-Factory/3.1 (https://github.com/Akiira125/free-ai-video-generator)",
        url,
    ])
    with Image.open(BytesIO(data)) as image:
        return ImageOps.exif_transpose(image).convert("RGB")


def make_opening(source: Path, out: Path) -> None:
    plan = json.loads(source.read_text(encoding="utf-8"))
    if plan["voice"] != VOICE:
        raise ValueError(f"Opening narration requires Kokoro {VOICE}")
    out.mkdir(parents=True, exist_ok=False)
    narrator = KokoroNarrator(VOICE)
    tracks = []
    shots = []
    timeline = []
    story = []
    assets = {}
    elapsed = 0

    for index, scene in enumerate(plan["scenes"]):
        speech = narrator.synthesize(scene["narration"])
        if not np.isfinite(speech).all() or np.max(np.abs(speech)) < 0.001:
            raise RuntimeError(f"Invalid narration audio for {scene['id']}")
        head = round(SAMPLE_RATE * (0.32 if index == 0 else 0.14))
        tail = round(SAMPLE_RATE * 0.32)
        frames = (len(speech) + head + tail + SAMPLES_PER_FRAME - 1) // SAMPLES_PER_FRAME
        length = frames * SAMPLES_PER_FRAME
        tracks.append(np.pad(speech, (head, length - head - len(speech))))
        timeline.append(length)

        url = scene["image"]
        if url not in assets:
            assets[url] = load_image(url)
        asset = assets[url]
        if scene["id"] == "record-margin":
            asset = asset.crop((0, asset.height // 3, asset.width, asset.height))
        poster = compose(asset, scene["label"], index == 0)
        still = out / f"shot-{index:02}.jpg"
        poster.save(still, quality=95)
        shots.append(poster.resize((480, 270), Image.Resampling.LANCZOS))

        # One eased drift per shot, under a six-percent zoom. Fade with
        # overlapping visual and speech pauses while keeping the timeline intact.
        progress = f"on/{max(1, frames-1)}"
        eased = f"({progress})*({progress})*(3-2*({progress}))"
        zoom = f"1.012+0.048*({eased})" if index % 2 == 0 else f"1.060-0.048*({eased})"
        duration = frames / FPS
        camera = (f"scale=3840:2160,zoompan=z='{zoom}':"
                  f"x='(iw-iw/zoom)/2':y='(ih-ih/zoom)/2':d={frames}:s=1920x1080:fps={FPS},"
                  "setsar=1,fade=in:st=0:d=0.16,"
                  f"fade=out:st={duration-0.16:.6f}:d=0.16")
        footage = out / f"shot-{index:02}.mp4"
        ffmpeg("-i", still, "-vf", camera, "-frames:v", frames, "-an", "-c:v",
               "libx264", "-threads", "3", "-preset", "veryfast", "-crf", "19",
               "-pix_fmt", "yuv420p", footage)
        story.append({"id": scene["id"], "footage": footage.name,
                      "audio": f"speech-{index:02}.wav", "narration": scene["narration"]})
        scene["start"] = elapsed / SAMPLE_RATE
        elapsed += length
        scene["end"] = elapsed / SAMPLE_RATE

    duration = elapsed / SAMPLE_RATE
    if not 120 <= duration <= 180:
        raise RuntimeError(f"Kokoro opening is {duration:.3f}s. Edit narration to fit 120–180s.")

    # Use the same narration treatment as the project's prior Kokoro A/B.
    sf.write(out / "raw.wav", np.concatenate(tracks), SAMPLE_RATE, subtype="PCM_24")
    ffmpeg("-i", out / "raw.wav", "-af",
           "highpass=f=70,acompressor=threshold=0.125:ratio=2:attack=20:release=150,"
           "loudnorm=I=-19:TP=-2:LRA=11",
           "-ar", SAMPLE_RATE, "-c:a", "pcm_s24le", out / "narration.wav")
    narration, rate = sf.read(out / "narration.wav")
    if rate != SAMPLE_RATE or abs(len(narration) - elapsed) > SAMPLES_PER_FRAME:
        raise RuntimeError(f"Mastering changed the narration timeline: {len(narration)} vs {elapsed} samples")
    narration = np.pad(narration[:elapsed], (0, max(0, elapsed - len(narration))))
    offset = 0
    for scene, length in zip(story, timeline):
        sf.write(out / scene["audio"], narration[offset:offset+length], SAMPLE_RATE, subtype="PCM_24")
        offset += length

    # Original procedural ambience based on the previous A/B bed, at a lower
    # level and with rounded entrances and exits. No third-party music.
    seconds = np.arange(elapsed) / SAMPLE_RATE
    envelope = np.minimum(1, np.minimum(seconds, (duration - seconds)) / 2)
    ambience = sum(np.sin(2 * np.pi * f * seconds + 0.12 * np.sin(2 * np.pi * 0.13 * seconds))
                    for f in (55, 82.4, 110, 164.81)) / 4
    sf.write(out / "bed.wav", ambience * envelope * 0.03, SAMPLE_RATE, subtype="PCM_24")
    plan["audio"] = {"engine": "Kokoro-82M", "voice": VOICE, "speed": 0.95,
                     "sample_rate": SAMPLE_RATE, "ambience": "Original procedural audio"}
    plan["duration"] = duration
    (out / "credits-and-timeline.json").write_text(json.dumps(plan, ensure_ascii=False, indent=2) + "\n",
                                                   encoding="utf-8")

    contact = Image.new("RGB", (960, 270 * ((len(shots) + 1) // 2)), "#101c25")
    for index, shot in enumerate(shots):
        contact.paste(shot, ((index % 2) * 480, (index // 2) * 270))
    contact.save(out / "storyboard.jpg", quality=91)
    manifest = {"project_id": "franklin-opening", "settings": {
        "width": 1920, "height": 1080, "fps": FPS,
        "narration_volume": 1.0, "bgm_volume": 0.4,
    }, "scenes": story, "bgm": "bed.wav"}
    (out / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(f"Kokoro {VOICE}: {duration:.3f}s across {len(story)} scenes", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    make_opening(args.source, args.out)
