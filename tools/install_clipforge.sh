#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
DEST="${AVF_CLIPFORGE_HOME:-$ROOT/.clipforge}"
PYTHON="${AVF_PYTHON:-python3.11}"
PIN=78420b5cf6e6d8aed9b06bd44b58f397b029a733

command -v ffmpeg >/dev/null
command -v ffprobe >/dev/null
if [ ! -d "$DEST/.git" ]; then
  git clone https://github.com/JASMEHRR/clipforge.git "$DEST"
fi
git -C "$DEST" checkout --detach "$PIN"
"$PYTHON" -m venv "$DEST/.venv"
# Keep ClipForge's source pinned. The upstream 0.10.14 wheel is unavailable
# on the Ubuntu runner. 0.10.21 retains the legacy solutions face detector.
"$DEST/.venv/bin/python" - "$DEST" <<'PYTHON'
from pathlib import Path
import sys

root = Path(sys.argv[1])
replacements = {
    "mediapipe": "mediapipe==0.10.21",
    "numpy": "numpy==1.26.4",
    "jax": "jax==0.4.38",
    "jaxlib": "jaxlib==0.4.38",
    "opencv-contrib-python": "opencv-contrib-python==4.11.0.86",
    "opencv-python": "",
    "opencv-python-headless": "",
}
lines = (root / "requirements.txt").read_text(encoding="utf-8").splitlines()
resolved = [replacements.get(line.split("==", 1)[0], line) for line in lines]
(root / ".venv" / "avf-requirements.txt").write_text("\n".join(resolved) + "\n", encoding="utf-8")
PYTHON
"$DEST/.venv/bin/python" -m pip install -r "$DEST/.venv/avf-requirements.txt"
"$DEST/.venv/bin/python" -c 'import mediapipe as mp; assert mp.solutions.face_detection.FaceDetection'
"$DEST/.venv/bin/python" -m pip check
"$DEST/.venv/bin/python" "$DEST/pipeline.py" --help
