"""Deterministic 9:16 quiz/puzzle/promotion renderer, no network or paid API.

Usage: python -m short_factory.render --input examples/logic_quest.json --out output/logic_quest.mp4
"""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import tempfile
import textwrap
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

FORMATS = {"quiz", "sudoku", "logic_quest", "four_pics", "math", "daily_challenge", "book_promo", "game_promo", "long_excerpt"}
STAGES = ("hook", "question", "reveal", "cta")
DEFAULT_DURATIONS = {"hook": 2.0, "question": 7.0, "reveal": 4.0, "cta": 3.0}


def load_spec(path: Path) -> dict:
    spec = json.loads(path.read_text(encoding="utf-8"))
    if spec.get("format") not in FORMATS:
        raise ValueError(f"Unknown format: {spec.get('format')!r}")
    for key in ("title", "question", "answer"):
        if not isinstance(spec.get(key), str) or not spec[key].strip():
            raise ValueError(f"Required non-empty text: {key}")
        if len(spec[key]) > 1200:
            raise ValueError(f"Text too long: {key}")
    if not spec.get("rights_confirmed", False):
        raise ValueError("Source and publishing rights must be confirmed explicitly")
    durations = {**DEFAULT_DURATIONS, **spec.get("durations", {})}
    if any(not isinstance(durations[s], (int, float)) or not 0.3 <= durations[s] <= 180 for s in STAGES):
        raise ValueError("Stage durations must be between 0.3 and 180 seconds")
    spec["durations"] = durations
    return spec


def _font(size: int, bold=False):
    name = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
    for directory in ("/usr/share/fonts/truetype/dejavu", "C:/Windows/Fonts", "/usr/local/share/fonts"):
        candidate = Path(directory) / name
        if candidate.exists():
            return ImageFont.truetype(str(candidate), size)
    return ImageFont.truetype(name, size)


def _wrap(draw: ImageDraw.ImageDraw, text: str, font, max_width: int) -> list[str]:
    lines = []
    for paragraph in text.splitlines():
        current = ""
        for word in paragraph.split():
            candidate = word if not current else f"{current} {word}"
            if draw.textbbox((0, 0), candidate, font=font)[2] <= max_width:
                current = candidate
            else:
                if current:
                    lines.append(current)
                current = word
        lines.append(current)
    return lines or [""]


def _card(spec: dict, stage: str, path: Path, width: int, height: int) -> None:
    base = Image.new("RGB", (width, height), (14, 22, 43))
    draw = ImageDraw.Draw(base)
    margin = max(10, width // 16)
    draw.rounded_rectangle((margin, margin, width - margin, height - margin), radius=width // 18, fill=(26, 42, 70), outline=(81, 140, 181), width=max(1, width // 240))
    accent = (92, 206, 181)
    draw.rounded_rectangle((margin, margin, width - margin, margin + max(4, height // 95)), radius=5, fill=accent)
    title_font = _font(max(13, width // 17), bold=True)
    body_font = _font(max(12, width // 21), bold=stage == "reveal")
    small_font = _font(max(10, width // 33))
    stage_label = {"hook": "READY?", "question": "YOUR CHALLENGE", "reveal": "THE ANSWER", "cta": "NEXT CHALLENGE"}[stage]
    draw.text((margin * 2, margin * 2), stage_label, font=small_font, fill=accent)
    title = _wrap(draw, spec["title"], title_font, width - margin * 4)
    y = margin * 3 + max(16, width // 15)
    for line in title[:3]:
        draw.text((margin * 2, y), line, font=title_font, fill="white")
        y += title_font.size * 1.35
    content = {"hook": spec.get("hook", "Can you solve this?"), "question": spec["question"], "reveal": spec["answer"], "cta": spec.get("cta", "Follow for the next challenge!")}[stage]
    if stage == "question" and spec.get("choices"):
        content += "\n" + "\n".join(f"{chr(65+i)}. {opt}" for i, opt in enumerate(spec["choices"][:4]))
    blocks = _wrap(draw, content, body_font, width - margin * 4)
    available = int(height * 0.66 - y)
    line_height = int(body_font.size * 1.5)
    if line_height * len(blocks) > available:
        raise ValueError(f"Text overflow for stage {stage}: shorten question or use larger image")
    y = max(y + margin, int((height + y - len(blocks) * line_height) / 2))
    for line in blocks:
        draw.text((margin * 2, y), line, font=body_font, fill=(249, 224, 120) if stage == "reveal" else "white")
        y += line_height
    footer = spec.get("brand", "AI Video Factory")
    draw.text((margin * 2, height - margin * 2 - small_font.size), footer[:70], font=small_font, fill=(168, 186, 206))
    base.save(path)


def _run(command: list[str]) -> None:
    completed = subprocess.run(command, capture_output=True, text=True, timeout=600)
    if completed.returncode:
        raise RuntimeError(f"ffmpeg failed: {completed.stderr[-2500:]}")


def render(spec: dict, output: Path, *, width=1080, height=1920, fps=24) -> dict:
    if width < 160 or height < 256 or fps < 5 or width % 2 or height % 2:
        raise ValueError("Need even dimensions >=160x256 and fps >=5")
    if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
        raise RuntimeError("ffmpeg and ffprobe must be installed")
    output = output.resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="avf_shorts_") as td:
        temp = Path(td)
        clips = []
        for index, stage in enumerate(STAGES):
            png = temp / f"{index}.png"
            mp4 = temp / f"{index}.mp4"
            _card(spec, stage, png, width, height)
            duration = float(spec["durations"][stage])
            frames = max(1, round(duration * fps))
            vf = f"zoompan=z='min(zoom+0.0007,1.04)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s={width}x{height}:fps={fps},format=yuv420p"
            _run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-loop", "1", "-framerate", str(fps), "-i", str(png), "-vf", vf, "-frames:v", str(frames), "-an", "-c:v", "libx264", "-preset", "veryfast", "-pix_fmt", "yuv420p", str(mp4)])
            clips.append(mp4)
        manifest = temp / "concat.txt"
        manifest.write_text("\n".join("file '" + str(p).replace("'", "'\\''") + "'" for p in clips) + "\n", encoding="utf-8")
        _run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(manifest), "-c", "copy", str(output)])
    result = {"format": spec["format"], "status": "draft_review_required", "video": str(output), "width": width, "height": height, "fps": fps, "duration_requested": sum(spec["durations"][stage] for stage in STAGES), "stages": list(STAGES), "rights_confirmed_by_content_owner": True, "estimated_api_cost_usd": 0, "audio": "none", "source": spec.get("source", "user_original")}
    output.with_suffix(".json").write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--width", type=int, default=1080)
    parser.add_argument("--height", type=int, default=1920)
    parser.add_argument("--fps", type=int, default=24)
    args = parser.parse_args()
    print(json.dumps(render(load_spec(args.input), args.out, width=args.width, height=args.height, fps=args.fps), indent=2))


if __name__ == "__main__":
    main()
