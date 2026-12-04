"""Sample actual Franklin masters at comparable editorial checkpoints."""
import argparse
import base64
from io import BytesIO
import json
from pathlib import Path
import re
import subprocess
from textwrap import wrap

from PIL import Image, ImageDraw


SAMPLES = (0.25, 5, 15, 30, 60)


def frame_at(video, position):
    content = subprocess.check_output([
        "ffmpeg", "-nostdin", "-v", "error", "-ss", str(position), "-i", str(video),
        "-frames:v", "1", "-vf", "scale=256:144", "-f", "image2pipe", "-vcodec", "png", "-",
    ])
    with Image.open(BytesIO(content)) as frame:
        return frame.convert("RGB")


def inspect_sound(video):
    run = subprocess.run([
        "ffmpeg", "-nostdin", "-hide_banner", "-i", str(video), "-vn",
        "-af", "ebur128=peak=true", "-f", "null", "-",
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True)
    summary = run.stderr.rsplit("Summary:", 1)[1]
    result = {}
    for pattern, key in [(r"I:\s+(-?[\d.]+) LUFS", "integrated_lufs"),
                         (r"LRA:\s+(-?[\d.]+) LU", "loudness_range_lu"),
                         (r"Peak:\s+(-?[\d.]+) dBFS", "true_peak_dbtp")]:
        result[key] = float(re.search(pattern, summary).group(1))
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("review", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    sheet = Image.new("RGB", (256 * len(SAMPLES), 168 * 3), "#141a1d")
    draw = ImageDraw.Draw(sheet)
    report = {}
    for row, variant in enumerate("abc"):
        directory = args.review / f"franklin-v4-opening-{variant}"
        video = directory / f"franklin-v4-opening-{variant}.mp4"
        technical = json.loads((directory / "technical-qa.json").read_text(encoding="utf-8"))
        report[variant] = {**technical, **inspect_sound(video)}
        for column, position in enumerate(SAMPLES):
            x, y = column * 256, row * 168
            sheet.paste(frame_at(video, position), (x, y))
            draw.text((x + 8, y + 149), f"{variant.upper()} | {position:g}s", fill="white")
    path = args.out / "franklin-v4-compare.jpg"
    sheet.save(path, quality=80)
    (args.out / "qa.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    print("FRAME_SHEET_START")
    for line in wrap(base64.b64encode(path.read_bytes()).decode("ascii"), width=100):
        print(line)
    print("FRAME_SHEET_END")


if __name__ == "__main__":
    main()
