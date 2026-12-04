"""Check timing, caption bounds and audio provenance for the Franklin review."""
import json
from pathlib import Path
import re
import subprocess
import sys

import numpy as np

from tools.clipforge_drafts import SRT_TIMESTAMP, bound_srt, srt_seconds

RATE = 8000


def pcm(path):
    data = subprocess.check_output([
        "ffmpeg", "-nostdin", "-v", "error", "-i", str(path),
        "-map", "0:a:0", "-ac", "1", "-ar", str(RATE), "-f", "f32le", "-",
    ])
    return np.frombuffer(data, dtype="<f4")


def compare_audio(original, rendered, start_seconds, label):
    # Compare voiced windows with the source, allowing small encoding/seek offsets.
    # A regenerated voice will not correlate with the original waveform.
    start = round(start_seconds * RATE)
    lag = round(0.18 * RATE)
    results = []
    for fraction in (0.20, 0.50, 0.80):
        center = round(fraction * len(rendered))
        offsets = range(center - 2*RATE, center + 2*RATE, RATE//2)
        offset = max(offsets, key=lambda x: np.std(rendered[x:x+RATE]))
        sample = rendered[offset:offset+RATE].astype("float64")
        sample -= sample.mean()
        region = original[start+offset-lag:start+offset+RATE+lag].astype("float64")
        if len(region) != RATE + 2*lag or sample.std() < 0.002:
            raise RuntimeError(f"No comparable audible speech: {label}")
        correls = np.correlate(region, sample, "valid")
        index = correls.argmax()
        reference = region[index:index+RATE]
        score = correls[index] / (np.linalg.norm(sample) * np.linalg.norm(reference-reference.mean()))
        if not np.isfinite(score) or score < 0.75:
            raise RuntimeError(f"Original narration check failed for {label}: {score:.3f}")
        offset_ms = round(float((index-lag)*1000/RATE), 1)
        if abs(offset_ms) > 40:
            raise RuntimeError(f"Audio alignment exceeds 40 ms for {label}: {offset_ms} ms")
        results.append({"correlation": round(float(score), 3), "offset_ms": offset_ms})
    return results



def main(root):
    opening = root / "franklin-opening-1080p.mp4"
    source = pcm(root / "narration.wav")
    horizontal = pcm(opening)
    draft = root / "shorts" / "drafts"
    clip, = json.loads((draft / "clips.json").read_text(encoding="utf-8"))
    vertical = pcm(draft / clip["video"])
    checks = {
        "opening_seconds": len(horizontal) / RATE,
        "vertical_seconds": len(vertical) / RATE,
        "opening_vs_kokoro": compare_audio(source, horizontal, 0, "opening"),
        "vertical_vs_opening": compare_audio(horizontal, vertical, clip["source_start"], "clip"),
    }

    caption_file = draft / clip["captions"]
    bound_srt(caption_file, clip["duration"])
    text = caption_file.read_text(encoding="utf-8")
    stamp = f"({SRT_TIMESTAMP})"
    intervals = [(srt_seconds(first), srt_seconds(second))
                 for first, second in re.findall(stamp + r" --> " + stamp, text)]
    bad = [(start, end) for start, end in intervals
           if not 0 <= start < end <= clip["duration"]]
    if not intervals or bad or len(intervals) != text.count("-->"):
        raise RuntimeError(f"Invalid SRT cues for {clip['duration']:.3f}s: {bad}; "
                           f"{len(intervals)} parsed of {text.count('-->')}")
    checks["vertical_caption_cues"] = len(intervals)
    (root / "quality.json").write_text(json.dumps(checks, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(checks, indent=2), flush=True)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
