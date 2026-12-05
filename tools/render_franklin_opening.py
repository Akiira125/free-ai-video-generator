"""Prepare the first scenes of the Franklin documentary for MoneyPrinterTurbo."""
import argparse
from io import BytesIO
import json
from pathlib import Path
import subprocess

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps
import soundfile as sf

from camera_motion import camera_filter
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
    overlay = Image.new("RGBA", SIZE)
    draw = ImageDraw.Draw(overlay)
    font = ImageFont.truetype(str(FONT_ROOT / "DejaVuSans.ttf"), 24)
    draw.text((960, 1030), label, font=font, anchor="ms", fill="#f3e6cf",
              stroke_width=2, stroke_fill="#0b151d")
    if title:
        font = ImageFont.truetype(str(FONT_ROOT / "DejaVuSerif.ttf"), 58)
        draw.text((75, 120), "The Franklin\nExpedition", font=font, spacing=12,
                  fill="#f3e6cf", stroke_width=2, stroke_fill="#0b151d")
    return canvas, overlay


def evidence_diagram(scene):
    image = Image.new("RGB", (1480, 900), "#13242e")
    draw = ImageDraw.Draw(image)
    title = ImageFont.truetype(str(FONT_ROOT / "DejaVuSerif.ttf"), 58)
    body = ImageFont.truetype(str(FONT_ROOT / "DejaVuSans.ttf"), 44)
    draw.text((120, 122), scene["chapter"], font=title, fill="#f3e6cf")
    for idx, item in enumerate(scene["diagram"]):
        y = 319 + idx * 164
        color = "#f3ca86" if idx == scene["highlight"] else "#bdcbd0"
        if idx:
            draw.line((170, y - 146, 170, y - 18), fill="#69818d", width=4)
        draw.ellipse((154, y - 15, 186, y + 17), fill=color)
        draw.text((248, y), item, font=body, anchor="lm", fill=color)
    return image


def load_image(url):
    data = subprocess.check_output([
        "curl", "--fail", "--silent", "--show-error", "--location",
        "--retry", "3", "--connect-timeout", "15", "--max-time", "75",
        "--user-agent", "AI-Video-Factory/3.1 (https://github.com/Akiira125/free-ai-video-generator)",
        url,
    ])
    with Image.open(BytesIO(data)) as image:
        return ImageOps.exif_transpose(image).convert("RGB")


def make_opening(source: Path, out: Path, reuse: Path | None = None, *, feature=False, chapter=False) -> None:
    plan = json.loads(source.read_text(encoding="utf-8"))
    if plan["voice"] != VOICE:
        raise ValueError(f"Opening narration requires Kokoro {VOICE}")
    out.mkdir(parents=True, exist_ok=False)
    narrator = None
    opening_count = 0
    original_audio = None
    if reuse is not None:
        previous = json.loads((reuse / "credits-and-timeline.json").read_text(encoding="utf-8"))
        opening_count = len(previous["scenes"])
        for original, incoming in zip(previous["scenes"], plan["scenes"][:opening_count], strict=True):
            if any(original[key] != incoming[key] for key in ("id", "narration", "image")):
                raise ValueError("Opening narration or source no longer matches approved master")
        original_audio, rate = sf.read(reuse / "narration.wav")
        if rate != SAMPLE_RATE:
            raise ValueError("Approved master has unexpected sample rate")
    tracks = []
    shots = []
    timeline = []
    story = []
    assets = {}
    elapsed = 0

    for index, scene in enumerate(plan["scenes"]):
        if index < opening_count:
            length = round((previous["scenes"][index]["end"] - previous["scenes"][index]["start"]) * SAMPLE_RATE)
            if length % SAMPLES_PER_FRAME:
                raise RuntimeError("Approved scene is not aligned to a video frame")
            frames = length // SAMPLES_PER_FRAME
        else:
            if narrator is None:
                narrator = KokoroNarrator(VOICE)
            speech = narrator.synthesize(scene["narration"])
            if not np.isfinite(speech).all() or np.max(np.abs(speech)) < 0.001:
                raise RuntimeError(f"Invalid narration audio for {scene['id']}")
            head = round(SAMPLE_RATE * (0.32 if index == 0 else 0.14))
            tail = round(SAMPLE_RATE * 0.32)
            frames = (len(speech) + head + tail + SAMPLES_PER_FRAME - 1) // SAMPLES_PER_FRAME
            length = frames * SAMPLES_PER_FRAME
            tracks.append(np.pad(speech, (head, length - head - len(speech))))
        timeline.append(length)

        if "diagram" in scene:
            asset = evidence_diagram(scene)
        else:
            url = scene["image"]
            if url not in assets:
                assets[url] = load_image(url)
            asset = assets[url]
        if scene["id"] == "record-margin" or scene.get("detail"):
            asset = asset.crop((0, asset.height // 3, asset.width, asset.height))
        poster, text = compose(asset, scene["label"], index == 0)
        still = out / f"shot-{index:02}.jpg"
        poster.save(still, quality=95)
        overlay = out / f"legend-{index:02}.png"
        text.save(overlay)
        poster.paste(text, mask=text.getchannel("A"))
        shots.append(poster.resize((480, 270), Image.Resampling.LANCZOS))

        duration = frames / FPS
        graph = (f"[0:v]{camera_filter(index, frames, *SIZE, FPS, travel=0.048)}[art];"
                 "[art][1:v]overlay=format=yuv444:repeatlast=1,"
                 "fade=in:st=0:d=0.16,"
                 f"fade=out:st={duration-0.16:.6f}:d=0.16[v]")
        footage = out / f"shot-{index:02}.mp4"
        ffmpeg("-i", still, "-i", overlay, "-filter_complex_threads", "3",
               "-filter_complex", graph, "-map", "[v]", "-frames:v", frames, "-an",
               "-c:v", "libx264", "-threads", "3", "-preset", "veryfast", "-crf", "23" if feature else "19",
               "-pix_fmt", "yuv420p", footage)
        story.append({"id": scene["id"], "footage": footage.name,
                      "audio": f"speech-{index:02}.wav", "narration": scene["narration"]})
        scene["start"] = elapsed / SAMPLE_RATE
        elapsed += length
        scene["end"] = elapsed / SAMPLE_RATE

    duration = elapsed / SAMPLE_RATE
    if feature and not chapter and duration < 1800:
        raise RuntimeError(f"Documentary is only {duration:.3f}s. Add authored material to reach 1800s.")
    if not feature and not 120 <= duration <= 180:
        raise RuntimeError(f"Kokoro opening is {duration:.3f}s. Edit narration to fit 120–180s.")

    # Use the same narration treatment as the project's prior Kokoro A/B.
    kept = sum(timeline[:opening_count])
    segments = []
    if original_audio is not None:
        if len(original_audio) != kept:
            raise RuntimeError("Approved narration length does not match the opening")
        segments.append(original_audio)
    if tracks:
        sf.write(out / "raw.wav", np.concatenate(tracks), SAMPLE_RATE, subtype="PCM_24")
        ffmpeg("-i", out / "raw.wav", "-af",
               "highpass=f=70,acompressor=threshold=0.125:ratio=2:attack=20:release=150,"
               "loudnorm=I=-19:TP=-2:LRA=11",
               "-ar", SAMPLE_RATE, "-c:a", "pcm_s24le", out / "new.wav")
        narration, rate = sf.read(out / "new.wav")
        remaining = elapsed - kept
        if rate != SAMPLE_RATE or abs(len(narration) - remaining) > SAMPLES_PER_FRAME:
            raise RuntimeError("Mastering changed the narration timeline")
        segments.append(np.pad(narration[:remaining], (0, max(0, remaining - len(narration)))))
    narration = np.concatenate(segments)
    sf.write(out / "narration.wav", narration, SAMPLE_RATE, subtype="PCM_24")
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
    if feature:
        start_times = {scene["id"]: scene["start"] for scene in plan["scenes"]}
        for chapter in plan["chapters"]:
            chapter["start"] = start_times[chapter["first_scene"]]
    (out / "credits-and-timeline.json").write_text(json.dumps(plan, ensure_ascii=False, indent=2) + "\n",
                                                   encoding="utf-8")

    contact = Image.new("RGB", (960, 270 * ((len(shots) + 1) // 2)), "#101c25")
    for index, shot in enumerate(shots):
        contact.paste(shot, ((index % 2) * 480, (index // 2) * 270))
    contact.save(out / "storyboard.jpg", quality=91)
    manifest = {"project_id": "franklin-feature" if feature else "franklin-opening", "settings": {
        "width": 1920, "height": 1080, "fps": FPS,
        "narration_volume": 1.0, "bgm_volume": 0.4,
    }, "scenes": story, "bgm": "bed.wav"}
    (out / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(f"Kokoro {VOICE}: {duration:.3f}s across {len(story)} scenes", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("--reuse", type=Path)
    parser.add_argument("--feature", action="store_true")
    parser.add_argument("--chapter", action="store_true")
    args = parser.parse_args()
    make_opening(args.source, args.out, args.reuse, feature=args.feature, chapter=args.chapter)
