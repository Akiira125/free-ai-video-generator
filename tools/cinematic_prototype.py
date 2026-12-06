"""Render a short, archive-based review cut using the existing Franklin pipeline."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess

import numpy as np
from PIL import Image, ImageOps
import soundfile as sf

from camera_motion import camera_filter
from kokoro_narration import KokoroNarrator, SAMPLE_RATE
from tools.cinematic_timeline import schedule
from tools.check_franklin_opening import compare_audio, pcm
from tools.franklin_v4_opening import create_bed
from tools.render_franklin_opening import FPS, SIZE, compose, evidence_diagram, ffmpeg, load_image

SAMPLES_PER_FRAME = SAMPLE_RATE // FPS


def write_json(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def prepare(source, out):
    plan = json.loads(source.read_text(encoding="utf-8"))
    scenes = plan["scenes"]
    if len({s["id"] for s in scenes}) != len(scenes):
        raise ValueError("Shot IDs must be unique")
    for scene in scenes:
        if scene["entity"] not in plan["continuity"] or not scene["rights"] or not scene["fact_sources"]:
            raise ValueError(f"Incomplete continuity or provenance for {scene['id']}")
    narrator = KokoroNarrator(plan["voice"])
    speech = [narrator.synthesize(scene["narration"]) for scene in scenes]
    if any(not np.isfinite(part).all() or np.max(np.abs(part)) < 0.001 for part in speech):
        raise ValueError("Invalid Kokoro audio")
    shots = schedule([len(part) for part in speech], [scene.get("hold_weight", 1) for scene in scenes],
                     plan["duration"] * FPS, SAMPLES_PER_FRAME)
    out.mkdir(parents=True, exist_ok=False)
    voice = np.zeros(shots[-1].end, dtype=np.float32)
    story = []
    images = {}
    contact = Image.new("RGB", (960, 270 * ((len(scenes) + 1) // 2)), "#101c25")
    for index, (scene, shot, part) in enumerate(zip(scenes, shots, speech, strict=True)):
        voice[shot.speech_start:shot.speech_end] = part
        frames = (shot.end - shot.start) // SAMPLES_PER_FRAME
        if scene.get("diagram"):
            asset = evidence_diagram(scene)
            scene["media_type"] = "original_static_graphic"
        else:
            url = scene["image"]
            if url not in images:
                images[url] = load_image(url)
            asset = images[url]
            if scene.get("detail"):
                asset = asset.crop((0, asset.height // 3, asset.width, asset.height))
            scene["media_type"] = "animated_archival_still"
        still, legend = compose(asset, scene["label"], False)
        still.paste(legend, mask=legend.getchannel("A"))
        contact.paste(ImageOps.contain(still, (480, 270)), (480 * (index % 2), 270 * (index // 2)))
        poster = out / f"shot-{index:02}.jpg"
        still.save(poster, quality=94)
        footage = out / f"shot-{index:02}.mp4"
        stationary = scene["media_type"] == "original_static_graphic"
        move = "null" if stationary else camera_filter(index, frames, *SIZE, FPS, travel=0.024)
        input_options = ["-loop", "1", "-framerate", FPS] if stationary else []
        ffmpeg(*input_options, "-i", poster, "-vf", move,
               "-frames:v", frames, "-an", "-c:v", "libx264", "-threads", 3, "-preset", "veryfast",
               "-crf", 22, "-pix_fmt", "yuv420p", footage)
        audio = f"speech-{index:02}.wav"
        story.append({"id": scene["id"], "footage": footage.name, "audio": audio, "narration": scene["narration"]})
        scene.update(start=shot.start / SAMPLE_RATE, end=shot.end / SAMPLE_RATE,
                     speech_start=shot.speech_start / SAMPLE_RATE, speech_end=shot.speech_end / SAMPLE_RATE,
                     transition="cut", movement="locked" if stationary else "slow camera move on still")
    contact.save(out / "storyboard.jpg", quality=91)
    sf.write(out / "raw.wav", voice, SAMPLE_RATE, subtype="PCM_24")
    ffmpeg("-i", out / "raw.wav", "-af",
           "highpass=f=70,loudnorm=I=-19:TP=-2:LRA=11",
           "-ar", SAMPLE_RATE, "-c:a", "pcm_s24le", out / "narration.wav")
    spoken, rate = sf.read(out / "narration.wav")
    if rate != SAMPLE_RATE or len(spoken) != len(voice):
        raise RuntimeError("Normalization changed the narration timeline")
    for shot, item in zip(shots, story, strict=True):
        sf.write(out / item["audio"], spoken[shot.start:shot.end], rate, subtype="PCM_24")
    plan["audio"] = {"engine": "Kokoro-82M", "voice": plan["voice"], "speed": 0.95,
                     "sample_rate": SAMPLE_RATE, "sound_sources": "Original procedural score and ambience"}
    bed(out / "bed.wav", plan)
    write_json(out / "credits-and-timeline.json", plan)
    write_json(out / "manifest.json", {"project_id": "cinematic-prototype-d", "settings": {
        "width": SIZE[0], "height": SIZE[1], "fps": FPS, "narration_volume": 1.0, "bgm_volume": 0.25,
    }, "scenes": story, "bgm": "bed.wav"})


def bed(path, plan):
    rate = plan["audio"]["sample_rate"]
    score_path = path.with_name("score.wav")
    cues = {"paper": "discovery", "ice": "tension", "sea": "exploration", "wind": "reflection"}
    score_plan = {**plan, "scenes": [{**scene, "cue": cues.get(scene["cue"], scene["cue"])}
                                    for scene in plan["scenes"]]}
    create_bed(score_plan, score_path)
    score, _ = sf.read(score_path)
    random = np.random.default_rng(42)
    for scene in plan["scenes"]:
        start, end = [round(scene[key] * rate) for key in ("start", "end")]
        if scene["cue"] in cues:
            t = np.arange(end - start) / rate
            coarse = random.standard_normal(2 + len(t) // 40)
            noise = np.interp(np.arange(len(t)), np.arange(len(coarse)) * 40, coarse)
            ramp = np.clip(np.minimum(t, len(t) / rate - t) / 0.4, 0, 1)
            variation = 0.45 + 0.55 * np.sin(2 * np.pi * 0.28 * t) ** 2
            score[start:end] += 0.008 * np.tanh(noise) * ramp * variation
        speech_start = round(scene["speech_start"] * rate)
        speech_end = round(scene["speech_end"] * rate)
        duck = np.interp(np.arange(start, end), [start, speech_start, speech_end, end], [1, 0.40, 0.40, 1])
        score[start:end] *= duck
    sf.write(path, score, rate, subtype="PCM_24")


def master(prepared, assembled, out):
    out.mkdir(parents=True, exist_ok=False)
    plan = json.loads((prepared / "credits-and-timeline.json").read_text(encoding="utf-8"))
    video = out / "Franklin_V2_Cinematic_Prototype_D.mp4"
    source = prepared / "narration.wav"
    ffmpeg("-i", assembled / "documentary.mp4", "-i", source, "-i", prepared / "bed.wav",
           "-filter_complex", "[1:a][2:a]amix=inputs=2:duration=first:normalize=0[a]",
           "-map", "0:v:0", "-map", "[a]", "-c:v", "copy", "-c:a", "aac",
           "-b:a", "192k", "-ar", 48000, "-movflags", "+faststart", video)
    streams = json.loads(subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_streams", "-of", "json", str(video)], text=True))["streams"]
    picture, audio = [next(s for s in streams if s["codec_type"] == kind) for kind in ("video", "audio")]
    duration = [float(s["duration"]) for s in (picture, audio)]
    if (picture["width"], picture["height"]) != SIZE or picture["r_frame_rate"] != "30/1":
        raise RuntimeError("Unexpected output video geometry or cadence")
    if any(abs(seconds - plan["duration"]) > 0.067 for seconds in duration):
        raise RuntimeError(f"Unexpected output duration: {duration}")
    ffmpeg("-xerror", "-i", video, "-map", "0:v:0", "-map", "0:a:0", "-f", "null", "-")
    alignment = compare_audio(pcm(source), pcm(video), 0, "D vs Kokoro")
    with video.open("rb") as stream:
        checksum = hashlib.file_digest(stream, "sha256").hexdigest()
    write_json(out / "technical-qa.json", {"seconds": duration, "dimensions": SIZE, "fps": FPS,
               "sha256": checksum, "speech_alignment": alignment, "decoded": True,
               "generated_video_shots": 0, "review_status": "awaiting editorial viewing"})
    for name in ("credits-and-timeline.json", "storyboard.jpg"):
        (out / name).write_bytes((prepared / name).read_bytes())


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("mode", choices=["prepare", "master"])
    cli.add_argument("paths", nargs="+", type=Path)
    args = cli.parse_args()
    {"prepare": prepare, "master": master}[args.mode](*args.paths)
