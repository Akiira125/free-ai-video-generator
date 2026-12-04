"""Master and verify a Franklin V4 opening for editorial review."""
import argparse
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import shutil
import subprocess

import numpy as np
import soundfile as sf

from tools.check_franklin_opening import compare_audio, pcm
from tools.render_franklin_opening import ffmpeg


# Original synthesized score, keyed to what an evidence beat is doing.
CUES = {
    "exploration": (55.0, 82.4, 110.0),
    "discovery": (65.4, 98.0, 130.8),
    "tension": (49.0, 73.4, 103.8),
    "reflection": (55.0, 82.4, 130.8),
}


def create_bed(plan, path):
    rate = plan["audio"]["sample_rate"]
    bed = np.zeros(round(plan["duration"] * rate), dtype=np.float64)
    for scene in plan["scenes"]:
        cue = scene["cue"]
        if cue == "silence":
            continue
        start = round(scene["start"] * rate)
        end = round(scene["end"] * rate)
        t = np.arange(end - start) / rate
        ramp = np.clip(np.minimum(t, (end - start) / rate - t) / 1.15, 0, 1)
        env = 0.5 - 0.5 * np.cos(np.pi * ramp)
        waves = [np.sin(2 * np.pi * f * t + 0.19 * np.sin(2 * np.pi * 0.14 * t))
                 for f in CUES[cue]]
        bed[start:end] = 0.016 * env * np.mean(waves, axis=0)
    sf.write(path, bed, rate, subtype="PCM_24")


def verify(video, narration, plan):
    streams = json.loads(subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_streams", "-of", "json", str(video)], text=True,
    ))["streams"]
    picture = next(stream for stream in streams if stream["codec_type"] == "video")
    audio = next(stream for stream in streams if stream["codec_type"] == "audio")
    video_seconds = float(picture["duration"])
    audio_seconds = float(audio["duration"])
    if (picture["width"], picture["height"]) != (1920, 1080) or Fraction(picture["r_frame_rate"]) != 30:
        raise RuntimeError("Review master must be 1920 × 1080 at 30 fps")
    if not 60 <= video_seconds <= 90 or abs(video_seconds - audio_seconds) > 0.1:
        raise RuntimeError(f"Unexpected review runtime or sync: {video_seconds=}, {audio_seconds=}")
    if abs(video_seconds - plan["duration"]) > 0.1:
        raise RuntimeError("MoneyPrinterTurbo output drifts from its source scene timeline")
    if plan["audio"]["voice"] != "af_heart" or plan["audio"]["speed"] != 0.95:
        raise RuntimeError("Unapproved narration voice or speed")
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-xerror", "-i", str(video),
                    "-map", "0:v:0", "-map", "0:a:0", "-f", "null", "-"], check=True)
    master_pcm = pcm(video)
    alignment = compare_audio(pcm(narration), master_pcm, 0, "Opening vs Kokoro")
    with video.open("rb") as stream:
        checksum = hashlib.file_digest(stream, "sha256").hexdigest()
    return {
        "variant": plan["variant"],
        "direction": plan["editorial_direction"],
        "duration_seconds": round(video_seconds, 3),
        "audio_duration_seconds": round(audio_seconds, 3),
        "resolution": [1920, 1080],
        "fps": 30,
        "decoded_both_streams": True,
        "voice": plan["audio"],
        "narration_waveform_checks": alignment,
        "mp4_sha256": checksum,
        "review_status": "awaiting editorial choice",
    }


def master(prepared, assembled, out, version):
    plan = json.loads((prepared / "credits-and-timeline.json").read_text(encoding="utf-8"))
    if plan["variant"].lower() != version:
        raise ValueError(f"Plan and requested variant differ: {version}")
    out.mkdir(parents=True, exist_ok=False)
    plan["audio"]["ambience"] = "Original procedural scene cues, with an unscored opening beat"
    bed = prepared / "v4-bed.wav"
    create_bed(plan, bed)
    narration = prepared / "narration.wav"
    video = out / f"franklin-v4-opening-{version}.mp4"
    ffmpeg("-i", assembled / "documentary.mp4", "-i", narration, "-i", bed,
           "-filter_complex", "[1:a][2:a]amix=inputs=2:duration=first:normalize=0[a]",
           "-map", "0:v:0", "-map", "[a]", "-c:v", "copy", "-c:a", "aac",
           "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", video)
    report = verify(video, narration, plan)
    for filename, data in [("technical-qa.json", report), ("credits-and-timeline.json", plan)]:
        (out / filename).write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n",
                                    encoding="utf-8")
    shutil.copyfile(prepared / "storyboard.jpg", out / "storyboard.jpg")
    print(json.dumps(report, ensure_ascii=False, indent=2), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("prepared", type=Path)
    parser.add_argument("assembled", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("version", choices=("a", "b", "c"))
    args = parser.parse_args()
    master(args.prepared, args.assembled, args.out, args.version)
