"""Run inside ClipForge's environment. Export drafts from a local video."""
import argparse
import json
from itertools import combinations
from math import isfinite
from pathlib import Path
import re
import shutil
import subprocess
import sys


SRT_TIMESTAMP = r"\d\d:\d\d:\d\d,\d{3}"


def srt_seconds(stamp):
    hours, minutes, seconds = stamp.replace(",", ".").split(":")
    return int(hours) * 3600 + int(minutes) * 60 + float(seconds)


def format_srt_timestamp(seconds):
    minutes, milliseconds = divmod(round(max(seconds, 0) * 1000), 60000)
    hours, minutes = divmod(minutes, 60)
    seconds, milliseconds = divmod(milliseconds, 1000)
    return f"{hours:02}:{minutes:02}:{seconds:02},{milliseconds:03}"


def bound_srt(path, duration):
    """ClipForge holds the last caption for 0.6s. Cap SRT cues at the video end."""
    entries = []
    limit = int(duration * 1000) / 1000
    for block in re.split(r"\n[ \t]*\n", path.read_text(encoding="utf-8").strip()):
        lines = block.splitlines()
        if len(lines) < 3:
            raise RuntimeError(f"Malformed SRT cue in {path}")
        match = re.fullmatch(f"({SRT_TIMESTAMP}) --> ({SRT_TIMESTAMP})", lines[1])
        if match is None:
            raise RuntimeError(f"Malformed SRT timestamp in {path}: {lines[1]}")
        start, end = map(srt_seconds, match.groups())
        end = min(end, limit)
        if start < end:
            entries.append("\n".join([
                str(len(entries) + 1),
                f"{format_srt_timestamp(start)} --> {format_srt_timestamp(end)}",
                *lines[2:],
            ]))
    if not entries:
        raise RuntimeError(f"No timed captions after clipping: {path}")
    path.write_text("\n\n".join(entries) + "\n", encoding="utf-8")


def select_editorial_candidates(ranked, windows):
    selected = []
    for window in windows:
        # Keep the existing ClipForge score inside each approved evidence beat.
        valid = [candidate for candidate in ranked
                 if window["start"] <= candidate["start"] <= window["last_start"]
                 and candidate["end"] <= window["end"]]
        if not valid:
            raise RuntimeError(f"No ClipForge candidate fits editorial window {window['id']}")
        selected.append(valid[0])
    return selected


def load_editorial_windows(path, count):
    windows = json.loads(path.read_text(encoding="utf-8-sig"))
    if not isinstance(windows, list) or len(windows) != count:
        raise ValueError(f"Supply exactly {count} editorial windows")
    prior_end = 0.0
    identifiers = set()
    for window in windows:
        key = window["id"]
        start, last_start, end = (window[field] for field in ("start", "last_start", "end"))
        if not isinstance(key, str) or not key.strip() or key in identifiers:
            raise ValueError(f"Missing or duplicate editorial window id: {key!r}")
        if any(type(value) not in (int, float) or not isfinite(value)
               for value in (start, last_start, end)):
            raise ValueError(f"Invalid timestamps for editorial window {key}")
        if not prior_end <= start <= last_start <= end - 30:
            raise ValueError(f"Overlapping or too short editorial window: {key}")
        prior_end = end
        identifiers.add(key)
    return windows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("video", type=Path)
    parser.add_argument("--engine", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--count", type=int, choices=range(1, 21), default=6)
    parser.add_argument("--preserve-source-audio", action="store_true")
    parser.add_argument("--timeline", type=Path, help="Spread review candidates across editorial chapters")
    parser.add_argument("--editorial-windows", type=Path,
                        help="Use explicit clip windows and latest permissible starts in seconds")
    args = parser.parse_args()
    windows_spec = load_editorial_windows(args.editorial_windows, args.count) if args.editorial_windows else None
    video = args.video.resolve(strict=True)
    engine = args.engine.resolve(strict=True)
    out = args.out.resolve()
    out.mkdir(parents=True, exist_ok=False)

    sys.path.insert(0, str(engine))
    import captions
    import highlights
    import llm
    from config import load_config
    from pipeline import run_job

    chapters = None
    if args.timeline:
        plan = json.loads(args.timeline.read_text(encoding="utf-8"))
        chapters = [chapter["start"] for chapter in plan["chapters"]] + [plan["duration"]]
    if args.timeline or windows_spec:
        build_windows = highlights.build_windows

        def dense_windows(transcript, cfg, max_windows=24):
            return build_windows(transcript, cfg, max_windows=max(max_windows, 210))

        highlights.build_windows = dense_windows

    # The upstream mock only samples the first ten windows and assigns
    # pseudo-random scores. Keep mock metadata but use ClipForge's existing
    # transcript scoring across every window for candidate selection.
    complete_json = llm.complete_json

    def complete_with_rule_based_highlights(task, schema_name, prompt, **kwargs):
        if task == "highlight_candidates":
            windows = kwargs["context"]["windows"]
            ranked = sorted(highlights.rule_based_candidates(windows, kwargs["cfg"]),
                            key=lambda candidate: candidate["score"], reverse=True)
            if windows_spec:
                return {"candidates": select_editorial_candidates(ranked, windows_spec)}
            if chapters:
                # Ships, first winter, ice, margin, Inuit accounts, wrecks.
                distinct = []
                for number in (1, 2, 3, 4, 5, 7):
                    distinct.extend([candidate for candidate in ranked
                                     if chapters[number] <= candidate["start"]
                                     and candidate["end"] <= chapters[number+1]][:1])
                return {"candidates": distinct}
            return {"candidates": ranked}
        return complete_json(task, schema_name, prompt, **kwargs)

    llm.complete_json = complete_with_rule_based_highlights

    caption_clip = captions.caption_clip

    def caption_with_bounded_words(video_path, words, *args, **kwargs):
        duration = float(subprocess.check_output([
            "ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
            "stream=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(video_path),
        ], text=True))
        bounded = []
        for word in words:
            start = max(0.0, float(word["start"]))
            end = min(duration, float(word["end"]))
            if end - start >= 0.002:
                bounded.append({**word, "start": start, "end": end})
        return caption_clip(video_path, bounded, *args, **kwargs)

    captions.caption_clip = caption_with_bounded_words
    captions._srt_ts = format_srt_timestamp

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
    cfg["style"]["cta"]["enabled"] = False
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
    if args.timeline:
        transcript = json.loads((out / "work" / ".done_transcribe.json").read_text(encoding="utf-8"))
        cfg["captions"]["max_words_per_line"] = 8
        captions_file = out / "documentary.en.srt"
        captions.write_srt(transcript["words"], captions_file, cfg)
        bound_srt(captions_file, plan["duration"])
    for clip, record in zip(clips, records):
        export = bundle / record["video"]
        if args.preserve_source_audio:
            # The crop pass can seek a few frames away from the transcript
            # boundary. Use the same source audio timeline as the subtitles.
            subprocess.run([
                "ffmpeg", "-nostdin", "-v", "error", "-i", clip["path"],
                "-ss", f"{record['source_start']:.6f}", "-i", str(video),
                "-map", "0:v:0", "-map", "1:a:0", "-af",
                f"apad,atrim=duration={record['duration']:.6f}", "-c:v", "copy",
                "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(export),
            ], check=True)
        else:
            shutil.copyfile(clip["path"], export)
        caption_file = bundle / record["captions"]
        shutil.copyfile(clip["srt"], caption_file)
        bound_srt(caption_file, record["duration"])
    (bundle / "clips.json").write_text(json.dumps(records, indent=2, ensure_ascii=False) + "\n",
                                       encoding="utf-8")


if __name__ == "__main__":
    main()
