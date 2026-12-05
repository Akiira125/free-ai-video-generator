"""Prepare and record an approval-gated publishing queue for rendered releases."""

from argparse import ArgumentParser
from datetime import datetime, timedelta, timezone
from hashlib import sha256
import json
from pathlib import Path
import sqlite3
from urllib.parse import urlparse


PLATFORMS = {
    "youtube": {"youtube.com", "youtu.be"},
    "youtube_shorts": {"youtube.com", "youtu.be"},
    "tiktok": {"tiktok.com"},
    "instagram_reels": {"instagram.com"},
    "facebook_reels": {"facebook.com", "fb.watch"},
}
DDL = """
CREATE TABLE IF NOT EXISTS posts (
  key TEXT PRIMARY KEY, brand TEXT NOT NULL, edition TEXT NOT NULL,
  platform TEXT NOT NULL, media_sha TEXT NOT NULL, media_path TEXT NOT NULL,
  metadata TEXT NOT NULL, target_at TEXT NOT NULL, status TEXT NOT NULL,
  approved_at TEXT, scheduled_ref TEXT, url TEXT UNIQUE, live_at TEXT,
  UNIQUE (brand, platform, media_sha)
);
CREATE TABLE IF NOT EXISTS measurements (
  key TEXT NOT NULL REFERENCES posts(key), recorded_at TEXT NOT NULL,
  metrics TEXT NOT NULL, PRIMARY KEY (key, recorded_at)
);
"""


def hash_file(path):
    with path.open("rb") as stream:
        return hash_stream(stream)


def hash_stream(stream):
    digest = sha256()
    for block in iter(lambda: stream.read(1024 * 1024), b""):
        digest.update(block)
    return digest.hexdigest()


def now():
    return datetime.now(timezone.utc).isoformat()


def dates(date):
    stamp = datetime.fromisoformat(date)
    if stamp.tzinfo is None:
        raise ValueError("Schedule requires an explicit timezone offset")
    return stamp


def make_queue(db, root, release_at):
    release = json.loads((root / "release-metadata.json").read_text(encoding="utf-8"))
    features = release.get("features")
    if features is None and release["edition"].startswith("franklin-1845"):
        # Compatibility for the first Franklin review bundle.
        features = [{"video": "franklin-documentary.mp4", "platform": "youtube",
                     "title": release["title"], "description_file": "youtube-description.txt",
                     "thumbnail": "franklin-thumbnail.jpg", "captions": "shorts/documentary.en.srt"}]
    if not features:
        raise ValueError("Release manifest must identify its feature assets")
    items = []
    anchor = dates(release_at)
    for feature in features:
        platform = feature["platform"]
        if platform not in PLATFORMS:
            raise ValueError(f"Unknown distribution platform: {platform}")
        metadata = {k: v for k, v in feature.items()
                    if k not in ("video", "platform", "description_file", "day_from_long_release")}
        if feature.get("description_file"):
            metadata["description"] = (root / feature["description_file"]).read_text(encoding="utf-8")
        items.append((root / feature["video"], platform,
                      anchor + timedelta(days=feature.get("day_from_long_release", 0)), metadata))
    for clip in release["clips"]:
        video = root / "shorts" / "drafts" / clip["video"]
        when = anchor + timedelta(days=clip["day_from_long_release"])
        items.extend((video, platform, when, clip[platform]) for platform in PLATFORMS if platform != "youtube")

    digests = {media: hash_file(media) for media in dict.fromkeys(item[0] for item in items)}
    for media, platform, when, metadata in items:
        digest = digests[media]
        key = sha256(f"{release['brand']}\n{platform}\n{digest}".encode()).hexdigest()[:20]
        db.execute(
            """INSERT INTO posts (key,brand,edition,platform,media_sha,media_path,metadata,target_at,status)
            VALUES (?,?,?,?,?,?,?,?, 'draft') ON CONFLICT (brand,platform,media_sha) DO NOTHING""",
            (key, release["brand"], release["edition"], platform, digest, str(media),
             json.dumps(metadata, ensure_ascii=False), when.isoformat()),
        )
    return len(items)


def check_url(platform, url):
    parsed = urlparse(url)
    host = parsed.hostname or ""
    if parsed.scheme != "https" or not parsed.path.strip("/") or not any(
        host == domain or host.endswith("." + domain) for domain in PLATFORMS[platform]
    ):
        raise ValueError(f"Provide a public {platform} post URL")


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--db", type=Path, required=True)
    commands = parser.add_subparsers(dest="command", required=True)
    draft = commands.add_parser("prepare")
    draft.add_argument("folder", type=Path)
    draft.add_argument("--release-at", required=True, help="ISO timestamp with timezone")
    commands.add_parser("list")
    approve = commands.add_parser("approve")
    approve.add_argument("key")
    scheduled = commands.add_parser("scheduled")
    scheduled.add_argument("key")
    scheduled.add_argument("platform_reference")
    live = commands.add_parser("live")
    live.add_argument("key")
    live.add_argument("verified_url")
    measure = commands.add_parser("measure")
    measure.add_argument("key")
    measure.add_argument("metrics", type=json.loads)
    args = parser.parse_args()
    args.db.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(args.db) as db:
        db.execute("PRAGMA foreign_keys=ON")
        db.row_factory = sqlite3.Row
        db.executescript(DDL)
        if args.command == "prepare":
            print(f"Prepared {make_queue(db, args.folder.resolve(), args.release_at)} release rows")
            return
        if args.command == "list":
            print(json.dumps([dict(row) for row in db.execute("SELECT * FROM posts ORDER BY target_at,platform")],
                             ensure_ascii=False, indent=2))
            return
        item = db.execute("SELECT * FROM posts WHERE key=?", (args.key,)).fetchone()
        if item is None:
            raise ValueError("Unknown draft key")
        if args.command == "approve":
            if hash_file(Path(item["media_path"])) != item["media_sha"]:
                raise ValueError("Approved media bytes have changed")
            updated = db.execute("UPDATE posts SET status='approved', approved_at=? WHERE key=? AND status='draft'",
                                 (now(), args.key))
        elif args.command == "scheduled":
            updated = db.execute("UPDATE posts SET status='scheduled', scheduled_ref=? WHERE key=? AND status='approved'",
                                 (args.platform_reference, args.key))
        elif args.command == "live":
            check_url(item["platform"], args.verified_url)
            updated = db.execute("UPDATE posts SET status='live', url=?, live_at=? WHERE key=? AND status IN ('approved','scheduled')",
                                 (args.verified_url, now(), args.key))
        else:
            if item["status"] != "live" or not isinstance(args.metrics, dict):
                raise ValueError("Measurements require a verified live item and a metrics JSON object")
            updated = db.execute("INSERT INTO measurements VALUES (?,?,?)",
                                 (args.key, now(), json.dumps(args.metrics)))
        if updated.rowcount != 1:
            raise ValueError("This state transition is unavailable")


if __name__ == "__main__":
    main()
