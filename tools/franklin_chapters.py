"""Split Franklin's plan for parallel rendering and rejoin its measured timelines."""
import argparse
import json
from pathlib import Path
import shutil
import subprocess

import soundfile as sf


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def write(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def split(source, chapter, out):
    plan = read(source)
    offsets = {scene["id"]: index for index, scene in enumerate(plan["scenes"])}
    start = offsets[plan["chapters"][chapter]["first_scene"]]
    end = (offsets[plan["chapters"][chapter + 1]["first_scene"]]
           if chapter + 1 < len(plan["chapters"]) else len(plan["scenes"]))
    plan["scenes"] = plan["scenes"][start:end]
    plan["chapters"] = [plan["chapters"][chapter]]
    write(out, plan)


def run(*arguments):
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", *map(str, arguments)], check=True)


def join(source, out):
    out.mkdir(parents=True, exist_ok=False)
    plan = None
    scenes, chapters, parts = [], [], []
    elapsed = 0.0
    sample_rate = 24000
    with sf.SoundFile(out / "narration.wav", mode="w", samplerate=sample_rate,
                      channels=1, subtype="PCM_24") as narration:
        for i in range(9):
            directory = (source / f"franklin-chapter-{i}").resolve(strict=True)
            data = read(directory / "credits-and-timeline.json")
            if plan is None:
                plan = data
            footage = directory / "picture.mp4"
            # Drop per-chapter AAC tracks before concatenating. The continuous
            # approved Kokoro stream is attached once on the final timeline.
            run("-i", directory / "documentary.mp4", "-map", "0:v", "-c:v", "copy", footage)
            parts.extend([f"file '{footage.as_posix()}'", f"duration {data['duration']:.9f}"])
            chapter = data["chapters"][0]
            chapter["start"] = elapsed
            chapters.append(chapter)
            for scene in data["scenes"]:
                scene["start"] += elapsed
                scene["end"] += elapsed
                scenes.append(scene)
            with sf.SoundFile(directory / "narration.wav") as audio:
                if audio.samplerate != sample_rate or len(audio) != round(data["duration"] * sample_rate):
                    raise RuntimeError(f"Unaligned chapter audio in {directory.name}")
                for samples in audio.blocks(blocksize=120000):
                    narration.write(samples)
            elapsed += data["duration"]
            shutil.copyfile(directory / "storyboard.jpg", out / f"storyboard-{i}.jpg")

    if elapsed < 1800:
        raise RuntimeError(f"Documentary is only {elapsed:.2f} seconds")
    concat = out / "chapters.ffconcat"
    concat.write_text("ffconcat version 1.0\n" + "\n".join(parts) + "\n", encoding="utf-8")
    run("-f", "concat", "-safe", "0", "-i", concat, "-map", "0:v", "-c:v", "copy",
        out / "franklin-documentary.mp4")
    plan.update(scenes=scenes, chapters=chapters, duration=elapsed)
    write(out / "credits-and-timeline.json", plan)
    print(f"Chapter assembly: {elapsed:.3f}s, {len(scenes)} scenes", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    split_args = sub.add_parser("split")
    split_args.add_argument("source", type=Path)
    split_args.add_argument("chapter", type=int, choices=range(9))
    split_args.add_argument("out", type=Path)
    join_args = sub.add_parser("join")
    join_args.add_argument("source", type=Path)
    join_args.add_argument("out", type=Path)
    args = parser.parse_args()
    if args.command == "split":
        split(args.source, args.chapter, args.out)
    else:
        join(args.source, args.out)
