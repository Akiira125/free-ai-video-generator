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
"$DEST/.venv/bin/python" -m pip install -r "$DEST/requirements.txt"
"$DEST/.venv/bin/python" -m pip check
"$DEST/.venv/bin/python" "$DEST/pipeline.py" --help
