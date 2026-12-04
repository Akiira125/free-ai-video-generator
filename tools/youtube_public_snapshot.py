"""Fetch dated public YouTube counters for known IDs via YouTube Data API v3."""
import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import re
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen


ID_PATTERNS = {"channels": r"UC[A-Za-z0-9_-]{22}", "videos": r"[A-Za-z0-9_-]{11}"}
PARTS = {"channels": "snippet,statistics,contentDetails",
         "videos": "snippet,statistics,contentDetails"}


def fetch_collection(resource, ids, key, opener=urlopen):
    unique_ids = list(dict.fromkeys(ids))
    pattern = ID_PATTERNS[resource]
    if any(not isinstance(item, str) or not re.fullmatch(pattern, item) for item in unique_ids):
        raise ValueError(f"{resource}: use valid public resource IDs")
    items = {}
    for start in range(0, len(unique_ids), 50):
        batch = unique_ids[start:start + 50]
        query = urlencode({"part": PARTS[resource], "id": ",".join(batch)})
        query += "&" + urlencode({"key": key})
        request = Request(f"https://www.googleapis.com/youtube/v3/{resource}?{query}")
        with opener(request, timeout=30) as response:
            payload = json.load(response)
        for item in payload["items"]:
            items[item["id"]] = {
                "published_at": item["snippet"].get("publishedAt"),
                "title": item["snippet"].get("title"),
                "channel_id": item["snippet"].get("channelId"),
                "statistics": item.get("statistics", {}),
                "duration": item.get("contentDetails", {}).get("duration"),
                "uploads": item.get("contentDetails", {}).get("relatedPlaylists", {}).get("uploads"),
            }
    return {"items": items, "unreturned_ids": [item for item in unique_ids if item not in items]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ids", type=Path, help='JSON containing "channels" and "videos" arrays')
    parser.add_argument("snapshot", type=Path, help="New dated JSON file")
    args = parser.parse_args()
    key = os.environ.get("AVF_YOUTUBE_API_KEY")
    if not key:
        parser.error("Set AVF_YOUTUBE_API_KEY before collecting a snapshot")
    if args.snapshot.exists():
        parser.error("Choose a new snapshot path")
    ids = json.loads(args.ids.read_text(encoding="utf-8-sig"))
    if not any(ids.get(resource) for resource in PARTS):
        parser.error("Supply known public channel or video IDs")
    try:
        snapshot = {resource: fetch_collection(resource, ids.get(resource, []), key)
                    for resource in PARTS}
    except HTTPError as error:
        parser.exit(1, f"YouTube Data API returned HTTP {error.code}; no snapshot written.\n")
    except URLError:
        parser.exit(1, "Could not reach YouTube Data API; no snapshot written.\n")
    snapshot["observed_at"] = datetime.now(timezone.utc).isoformat()
    snapshot["source"] = "https://developers.google.com/youtube/v3/docs"
    snapshot["source_endpoints"] = sorted(PARTS)
    args.snapshot.parent.mkdir(parents=True, exist_ok=True)
    with args.snapshot.open("x", encoding="utf-8") as output:
        json.dump(snapshot, output, ensure_ascii=False, indent=2)
        output.write("\n")


if __name__ == "__main__":
    main()
