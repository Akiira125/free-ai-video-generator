"""Prepare, reuse and package the Lost Index Franklin V2 production."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import tempfile

from tools.build_franklin_feature import build, CHAP_ROUTES


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def write(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def plan(project, output):
    with tempfile.TemporaryDirectory() as work:
        work = Path(work)
        for src, dst in [("v4/a.json", "opening.json"),
                         ("v4/feature-script-a.txt", "feature-script.txt"),
                         ("feature-assets.json", "feature-assets.json")]:
            shutil.copyfile(project / src, work / dst)
        for idx, route in enumerate([
            ["Greenhithe · 134 aboard", "Disko Bay · 129 continue", "Baffin Bay"],
            ["Disko Bay · July 1845", "Beechey · 1845–46", "First Arctic winter"],
        ]):
            CHAP_ROUTES[idx] = route
        data = build(work)
    data["title"] = "Two Messages, One Page: The Franklin Expedition"
    data["chapters"][0]["title"] = "Two messages on one page"
    write(output, data)


def ffmpeg(*args):
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", *map(str, args)], check=True)


def approved_opening(archive, output, validated):
    rendered = read(archive / "credits-and-timeline.json")
    expected = read(validated)
    signature = lambda data: [(s["id"], s["narration"]) for s in data["scenes"]]
    if rendered["variant"] != "A" or signature(rendered) != signature(expected):
        raise ValueError("Selected opening does not match the approved A script")
    if rendered["audio"]["voice"] != "af_heart" or rendered["audio"]["speed"] != .95:
        raise ValueError("Unexpected opening voice")
    video = archive / "franklin-v4-opening-a.mp4"
    with video.open("rb") as stream:
        digest = hashlib.file_digest(stream, "sha256").hexdigest()
    if digest != read(archive / "technical-qa.json")["mp4_sha256"]:
        raise ValueError("Opening master checksum changed")
    output.mkdir(exist_ok=False)
    shutil.copyfile(video, output / "documentary.mp4")
    shutil.copyfile(archive / "storyboard.jpg", output / "storyboard.jpg")
    samples = round(rendered["duration"] * 24000)
    ffmpeg("-i", video, "-vn", "-af",
           f"aresample=24000,apad,atrim=end_sample={samples}",
           "-ac", "1", "-c:a", "pcm_s24le", output / "narration.wav")
    rendered["chapters"] = expected["chapters"]
    # The complete verified plan includes both preview and body research.
    rendered["facts"] = expected["facts"]
    write(output / "credits-and-timeline.json", rendered)


def mux(root):
    # No new music on the reviewed opening: it already includes its approved
    # scene cues. The body uses the approved source narration without overlays.
    film = root / "franklin-documentary.mp4"
    joined = root / "franklin-v2-master.mp4"
    ffmpeg("-i", film, "-i", root / "narration.wav",
           "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy", "-c:a", "aac",
           "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", joined)
    joined.replace(film)
    probe = json.loads(subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_streams", "-of", "json", str(film)], text=True))
    video = next(s for s in probe["streams"] if s["codec_type"] == "video")
    audio = next(s for s in probe["streams"] if s["codec_type"] == "audio")
    if ((video["width"], video["height"]) != (1920, 1080) or
            not 1800 <= float(video["duration"]) <= 2700 or
            abs(float(video["duration"]) - float(audio["duration"])) > .2):
        raise ValueError("Unexpected feature video format, duration or A/V drift")


def package(root):
    from tools.check_franklin_opening import pcm, compare_audio

    data = read(root / "credits-and-timeline.json")
    clips_root = root / "shorts" / "drafts"
    clips = sorted(read(clips_root / "clips.json"), key=lambda x: x["source_start"])
    if len(clips) != 6:
        raise RuntimeError("Not all six requested Shorts were rendered")
    source = pcm(root / "franklin-documentary.mp4")
    quality = {"seconds": data["duration"], "approval_state": "technical_review",
               "master": compare_audio(pcm(root / "narration.wav"), source, 0, "documentary"),
               "shorts": []}
    for clip, index in zip(clips, (1, 2, 3, 4, 5, 7), strict=True):
        low, high = (data["chapters"][i]["start"] for i in (index, index + 1))
        if not low <= clip["source_start"] < clip["source_end"] <= high:
            raise ValueError(f"{clip['video']} does not belong to chapter {index}")
        quality["shorts"].append({
            "clip": clip["video"], "chapter": data["chapters"][index]["title"],
            "waveform": compare_audio(source, pcm(clips_root / clip["video"]), clip["source_start"], clip["video"]),
        })
    write(root / "quality.json", quality)
    lines = []
    for c in data["chapters"]:
        m, s = divmod(int(c["start"]), 60)
        lines.append(f"{m:02d}:{s:02d} {c['title']}")
    (root / "youtube-chapters.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Verified technical package: {data['duration']:.3f}s and 6 Shorts")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action", choices=["plan", "opening", "mux", "package"])
    cli.add_argument("paths", nargs="+", type=Path)
    args = cli.parse_args()
    globals()[{"opening": "approved_opening"}.get(args.action, args.action)](*args.paths)
