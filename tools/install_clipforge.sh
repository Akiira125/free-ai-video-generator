#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
DEST="$ROOT/.clipforge"
PIN=78420b5cf6e6d8aed9b06bd44b58f397b029a733
if [ ! -d "$DEST/.git" ]; then
  git clone https://github.com/JASMEHRR/clipforge.git "$DEST"
fi
git -C "$DEST" checkout --detach "$PIN"
python3.11 -m venv "$DEST/.venv"
"$DEST/.venv/bin/python" -m pip install -r "$DEST/requirements.txt"
"$DEST/.venv/bin/python" - "$DEST" <<'PY'
import sys, pathlib, yaml
p=pathlib.Path(sys.argv[1])
c=yaml.safe_load((p/'config.yaml').read_text())
c['llm']['provider']='mock'
c['viral_v2'].update(enabled=False,allow_upload=False)
c['upload'].update(auto_enabled=False,require_approval=True)
c['render'].update(compute='cpu',use_nvenc='never',parallel_workers=1)
c['clips'].update(min_seconds=30,max_seconds=60,target_count=6)
c['captions']['preset']='clean-minimal'
c['style']['enabled']=False
c['classify']['enabled']=False
(p/'config.yaml').write_text(yaml.safe_dump(c,sort_keys=False))
PY
"$DEST/.venv/bin/python" "$DEST/pipeline.py" --help
