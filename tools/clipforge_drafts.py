"""Run inside ClipForge's environment. Export drafts from a local video."""
import argparse
import json
from itertools import combinations
from pathlib import Path
import shutil
import subprocess
import sys


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("video", type=Path)
    parser.add_argument("--engine", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--count", type=int, choices=range(1, 21), default=6)
    args = parser.parse_args()
    video = args.video.resolve(strict=True)
    engine = args.engine.resolve(strict=True)
    out = args.out.resolve()
    out.mkdir(parents=True, exist_ok=False)

    sys.path.insert(0, str(engine))
    import highlights
    import llm
    from config import load_config
    from pipeline import run_job

    # The upstream mock only samples the first ten windows and assigns
    # pseudo-random scores. Keep mock metadata but use ClipForge's existing
    # transcript scoring across every window for candidate selection.
    complete_json = llm.complete_json

    def complete_with_rule_based_highlights(task, schema_name, prompt, **kwargs):
        if task == "highlight_candidates":
            windows = kwargs["context"]["windows"]
            return {"candidates": highlights.rule_based_candidates(windows, kwargs["cfg"])}
        return complete_json(task, schema_name, prompt, **kwargs)

    llm.complete_json = complete_with_rule_based_highlights

    cfg = load_config(engine / "config.yaml")
    cfg["llm"]["provider"] = "mock"
    cfg["viral_v2"].update(enabled=False, allow_upload=False)
    cfg["upload"].update(auto_enabled=False, require_approval=True)
    cfg["render"].update(compute="cpu", use_nvenc="never", parallel_workers=1)
    cfg["whisper"]["model_override"] = "small"
    cfg["clips"].update(min_seconds=30, max_seconds=60, target_count=args.count)
    cfg["captions"]["preset"] = "clean-minimal"
    cfg["reframe"]["output"].update(width=1080, height=1920)
    cfg["style"]["enabled"] = False
    cfg["classify"]["enabled"] = False

    job = run_job(str(video), cfg, provider="mock", job_dir=out / "work",
                  target_count=args.count, full_transcribe=True, style_refine=False,
                  aspect="9:16", subs_mode="ignore")
    clips = [clip for clip in job["clips"] if clip.get("kept")]
    if len(clips) != args.count:
        raise RuntimeError(f"ClipForge selected {len(clips)} clips, expected {args.count}")

    # ClipForge allows short shared context between distinct excerpts.
    for first, second in combinations(clips, 2):
        overlap = min(first["end"], second["end"]) - max(first["start"], second["start"])
        shorter = min(first["end"] - first["start"], second["end"] - second["start"])
        if shorter <= 0 or overlap / shorter >= 0.40:
            raise RuntimeError("ClipForge returned near-duplicate excerpts")

    records = []
    for clip in clips:
        path = Path(clip["path"])
        probe = json.loads(subprocess.check_output(
            ["ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", str(path)],
            text=True,
        ))
        duration = float(probe["format"]["duration"])
        video_stream = next(stream for stream in probe["streams"] if stream["codec_type"] == "video")
        has_audio = any(stream["codec_type"] == "audio" for stream in probe["streams"])
        if (video_stream["width"], video_stream["height"]) != (1080, 1920) or not has_audio:
            raise RuntimeError(f"Invalid vertical audio/video format: {path}")
        if not 30 <= duration <= 60:
            raise RuntimeError(f"Clip duration outside 30–60 seconds: {duration:.3f}s")
        srt = Path(clip["srt"])
        if "-->" not in srt.read_text(encoding="utf-8"):
            raise RuntimeError(f"No timed captions: {srt}")
        print(f"Verified {path.parent.name}: {duration:.3f}s, 1080x1920, audio and timed captions", flush=True)

        name = f"clip_{clip['index']:02d}"
        records.append({
            "video": name + ".mp4",
            "captions": name + ".srt",
            "duration": duration,
            "source_start": clip["start"],
            "source_end": clip["end"],
            "platforms": ["youtube_shorts", "tiktok", "instagram_reels", "facebook_reels"],
            "review_status": "pending",
            "social": clip["metadata"],
        })
    bundle = out / "drafts"
    bundle.mkdir()
    for clip, record in zip(clips, records):
        shutil.copyfile(clip["path"], bundle / record["video"])
        shutil.copyfile(clip["srt"], bundle / record["captions"])
    (bundle / "clips.json").write_text(json.dumps(records, indent=2, ensure_ascii=False) + "\n",
                                       encoding="utf-8")


if __name__ == "__main__":
    main()
