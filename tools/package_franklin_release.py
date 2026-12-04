"""Assemble the unapproved Franklin release package from measured media."""
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFont, ImageOps

from tools.check_franklin_opening import pcm, compare_audio

TITLES = [
    ("Why Franklin Chose Erebus and Terror", "How two Royal Navy bomb vessels were prepared for an Arctic expedition."),
    ("The Three Graves at Beechey Island", "What the graves reveal about Franklin’s first winter in the Arctic."),
    ("When the Ice Closed Around Franklin", "The first report from two ships trapped off King William Island."),
    ("The Message in the Margin", "One sheet, two reports, and the decision to abandon the ships."),
    ("The Inuit Accounts That Guided the Search", "How Inuit knowledge helped determine where modern teams should look."),
    ("How Franklin’s Missing Ships Were Found", "Two wreck discoveries, two different sites, and the questions that remain."),
]


def clock(seconds):
    hours, seconds = divmod(int(seconds), 3600)
    minutes, seconds = divmod(seconds, 60)
    return f"{hours}:{minutes:02}:{seconds:02}"


def main(root, ships):
    plan = json.loads((root / "credits-and-timeline.json").read_text(encoding="utf-8"))
    chapter_points = [item["start"] for item in plan["chapters"]]
    description = ("What happened after Erebus and Terror entered the Northwest Passage in 1845? "
                   "The Victory Point Record, Inuit testimony and archaeology trace the Franklin expedition.\n\n")
    description += "\n".join(f"{clock(item['start'])} {item['title']}" for item in plan["chapters"])
    description += "\n\nSources\n" + "\n".join(dict.fromkeys(plan["facts"]))
    description += "\nArchive credits and transformations are listed in the accompanying source ledger.\n"
    (root / "youtube-description.txt").write_text(description, encoding="utf-8")

    image = ImageOps.fit(Image.open(ships).convert("RGB"), (1280, 720))
    shade = Image.new("RGBA", (1280, 720))
    fade = ImageDraw.Draw(shade)
    for x in range(780):
        fade.line((x, 0, x, 720), fill=(7, 18, 27, int(230 * (1-(x/780)**1.4))))
    image = Image.alpha_composite(image.convert("RGBA"), shade).convert("RGB")
    draw = ImageDraw.Draw(image)
    font_dir = Path("/usr/share/fonts/truetype/dejavu")
    serif = ImageFont.truetype(str(font_dir / "DejaVuSerif-Bold.ttf"), 82)
    sans = ImageFont.truetype(str(font_dir / "DejaVuSans-Bold.ttf"), 26)
    draw.text((67, 179), "FRANKLIN EXPEDITION", font=sans, fill="#efc68b")
    draw.multiline_text((62, 249), "THE LAST\nMESSAGE", font=serif, spacing=0, fill="#fff3dc",
                        stroke_width=2, stroke_fill="#0b151d")
    image.save(root / "franklin-thumbnail.jpg", quality=91)

    film = root / "franklin-documentary.mp4"
    source = pcm(root / "narration.wav")
    film_audio = pcm(film)
    qa = {"duration_seconds": plan["duration"],
          "source_audio": compare_audio(source, film_audio, 0, "documentary"),
          "vertical": [], "publication_status": "awaiting_review"}
    metadata_path = root / "shorts" / "drafts" / "clips.json"
    clips = json.loads(metadata_path.read_text(encoding="utf-8"))
    distribution = []
    for order, entry in enumerate(sorted(clips, key=lambda clip: clip["source_start"])):
        video = metadata_path.parent / entry["video"]
        check = compare_audio(film_audio, pcm(video), entry["source_start"], entry["video"])
        qa["vertical"].append({"video": entry["video"], "audio": check})
        title, summary = TITLES[order]
        distribution.append({
            "video": entry["video"], "captions": entry["captions"], "day_from_long_release": 1 + order * 2,
            "source_chapter": plan["chapters"][max(i for i, time in enumerate(chapter_points)
                                                  if time <= entry["source_start"])]["title"],
            "youtube_shorts": {"title": title, "description": summary + " Watch the full Franklin documentary on our channel."},
            "tiktok": {"caption": summary + " #FranklinExpedition #MaritimeHistory"},
            "instagram_reels": {"caption": summary + " Watch the full documentary on YouTube. #FranklinExpedition #HistoryDocumentary"},
            "facebook_reels": {"caption": title + ". " + summary},
        })

    if len(distribution) != 6:
        raise RuntimeError("The launch package needs six verified clips")
    release = {"brand": "history-mysteries", "edition": "franklin-1845-en",
               "title": "The Franklin Expedition: The Last Message from Erebus and Terror",
               "approval_required": True, "publication": "awaiting_review",
               "long_video_release_day": 0, "clips": distribution}
    release["features"] = [{"video": "franklin-documentary.mp4", "platform": "youtube",
                            "title": release["title"], "description_file": "youtube-description.txt",
                            "thumbnail": "franklin-thumbnail.jpg", "captions": "shorts/documentary.en.srt"}]
    (root / "release-metadata.json").write_text(json.dumps(release, indent=2, ensure_ascii=False) + "\n",
                                                encoding="utf-8")
    (root / "quality.json").write_text(json.dumps(qa, indent=2) + "\n", encoding="utf-8")
    print(f"Review bundle: {plan['duration']:.2f} seconds, {len(clips)} verified clips", flush=True)


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
