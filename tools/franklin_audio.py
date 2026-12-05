"""Restore exact sample timing after the MoneyPrinterTurbo scene assembly."""
import json
from pathlib import Path
import subprocess
import sys
import wave

import numpy as np


def main(root, filename="franklin-opening-1080p.mp4"):
    opening = root / filename
    source = root / "narration.wav"
    credits = json.loads((root / "credits-and-timeline.json").read_text(encoding="utf-8"))
    rate = int(credits["audio"]["sample_rate"])
    duration = float(credits["duration"])
    seconds = np.arange(round(rate * duration)) / rate
    envelope = np.minimum(1, np.minimum(seconds, (duration - seconds)) / 2)
    ambience = sum(np.sin(2 * np.pi * f * seconds + 0.12 * np.sin(2 * np.pi * 0.13 * seconds))
                    for f in (55, 82.4, 110, 164.81)) / 4
    bed = root / "review-bed.wav"
    with wave.open(str(bed), "wb") as track:
        track.setparams((1, 2, rate, 0, "NONE", "not compressed"))
        track.writeframes((ambience * envelope * 0.03 * 32767).astype("<i2").tobytes())

    aligned = root / "aligned-master.mp4"
    subprocess.run([
        "ffmpeg", "-nostdin", "-v", "error", "-y", "-i", str(opening),
        "-i", str(source), "-i", str(bed),
        "-filter_complex", "[2:a]volume=0.4[bed];[1:a][bed]amix=inputs=2:duration=first:normalize=0[a]",
        "-map", "0:v:0", "-map", "[a]", "-c:v", "copy", "-c:a", "aac",
        "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", str(aligned),
    ], check=True)
    aligned.replace(opening)
    bed.unlink()


if __name__ == "__main__":
    main(Path(sys.argv[1]), *sys.argv[2:])
