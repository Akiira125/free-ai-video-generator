"""Render a prepared MoneyPrinterTurbo project and pass the result to ClipForge."""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--mpt-home", type=Path, required=True)
    parser.add_argument("--clipforge-home", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--smoke", action="store_true", help="Allow a short technical fixture")
    args = parser.parse_args()

    manifest = args.manifest.resolve(strict=True)
    engine = args.mpt_home.resolve(strict=True)
    out = args.out.resolve()
    out.mkdir(parents=True, exist_ok=False)
    scratch = out / "project"
    venv_python = Path("Scripts/python.exe") if os.name == "nt" else Path("bin/python")
    command = [str(engine / ".venv" / venv_python), "-m", "app.services.video_project",
               "--project", str(scratch)]
    subprocess.run([*command, "revise", str(manifest)], cwd=engine, check=True)
    report = json.loads(subprocess.check_output([*command, "render", "--stage-timeout", "1200"],
                                                cwd=engine, text=True))
    video = Path(report["export"]["path"])
    duration = float(subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=noprint_wrappers=1:nokey=1", str(video)], text=True,
    ))
    if not args.smoke and duration < 1800:
        raise RuntimeError(f"Rendered runtime is {duration:.1f}s. A documentary requires 1800s.")
    final = out / "documentary.mp4"
    shutil.copyfile(video, final)
    (out / "render.json").write_text(json.dumps({
        "engine": "MoneyPrinterTurbo v1.3.11", "duration": duration,
        "review_status": "pending", "technical_fixture": args.smoke,
    }, indent=2) + "\n", encoding="utf-8")
    print(f"Rendered and probed {final}: {duration:.2f} seconds", flush=True)

    if args.clipforge_home is None:
        return
    clipforge = args.clipforge_home.resolve(strict=True)
    subprocess.run([
        str(clipforge / ".venv" / venv_python),
        str(Path(__file__).with_name("clipforge_drafts.py").resolve()),
        str(final), "--engine", str(clipforge), "--out", str(out / "shorts"),
    ], cwd=clipforge, check=True)


if __name__ == "__main__":
    main()
