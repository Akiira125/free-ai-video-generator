#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
DEST="${AVF_MPT_HOME:-$ROOT/.moneyprinterturbo}"
PYTHON="${AVF_PYTHON:-python3.11}"
PIN=3482168e8958a73c48656634c750a5ce459224df

command -v ffmpeg >/dev/null
command -v ffprobe >/dev/null
if [ ! -d "$DEST/.git" ]; then
  git clone --branch v1.3.11 --depth 1 https://github.com/harry0703/MoneyPrinterTurbo.git "$DEST"
fi
git -C "$DEST" checkout --detach "$PIN"
uv sync --project "$DEST" --frozen --python "$PYTHON" --no-dev
(cd "$DEST" && .venv/bin/python -m app.services.video_project --help)
