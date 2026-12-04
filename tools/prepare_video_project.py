"""Prepare a MoneyPrinterTurbo manifest, synthesizing missing narration with Kokoro."""
import argparse
import json
from pathlib import Path

from kokoro_narration import SAMPLE_RATE, KokoroNarrator


def prepare(source: Path, out: Path, voice: str) -> Path:
    manifest = json.loads(source.read_text(encoding="utf-8"))
    media_root = source.parent
    seen = set()
    for scene in manifest["scenes"]:
        identifier = scene["id"]
        if identifier in seen:
            raise ValueError(f"Duplicate scene ID: {identifier}")
        seen.add(identifier)
        scene["footage"] = str((media_root / scene["footage"]).resolve(strict=True))
        if scene.get("audio"):
            scene["audio"] = str((media_root / scene["audio"]).resolve(strict=True))
    if manifest.get("bgm"):
        manifest["bgm"] = str((media_root / manifest["bgm"]).resolve(strict=True))

    out.mkdir(parents=True, exist_ok=False)
    narrator = None
    for number, scene in enumerate(manifest["scenes"], 1):
        if scene.get("audio") or not scene.get("narration", "").strip():
            continue
        if narrator is None:
            import soundfile as sf

            narrator = KokoroNarrator(voice)
        audio = out / f"narration_{number:04d}.wav"
        sf.write(audio, narrator.synthesize(scene["narration"]), SAMPLE_RATE)
        scene["audio"] = str(audio.resolve())

    path = out / "manifest.json"
    path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--voice", default="af_heart")
    args = parser.parse_args()
    prepare(args.manifest.resolve(strict=True), args.out, args.voice)


if __name__ == "__main__":
    main()
