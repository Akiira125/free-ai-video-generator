"""Build comparative long-form statistics from dated and sourced public observations."""
import argparse
import csv
from datetime import date
from pathlib import Path
from statistics import mean, median


def summarize(rows, recent_days=90):
    by_channel = {}
    seen = set()
    for row in rows:
        key = (row["channel"], row["video_url"])
        observed = date.fromisoformat(row["observed_on"])
        if key in seen or not all(key) or not row["source"]:
            raise ValueError(f"Duplicate or unsourced video: {key}")
        seen.add(key)
        group = by_channel.setdefault(row["channel"], [])
        if row["format"] != "long" or not row["views"] or not row["published"]:
            continue
        days = (observed - date.fromisoformat(row["published"])).days
        views = int(row["views"])
        if days < 0 or views < 0:
            raise ValueError(f"Negative count or age: {key}")
        group.append((views, days, row["video_url"]))
    output = []
    for channel, group in sorted(by_channel.items()):
        counts = [views for views, _, _ in group]
        recent = [views for views, days, _ in group if days <= recent_days]
        speed = [views / days for views, days, _ in group if days]
        output.append({
            "channel": channel,
            "long_sample_n": len(group),
            "mean_sample_views": round(mean(counts), 2) if counts else "",
            "median_sample_views": median(counts) if counts else "",
            "recent_sample_n": len(recent),
            "median_recent_sample_views": median(recent) if recent else "",
            "median_sample_lifetime_views_per_day": round(median(speed), 2) if speed else "",
        })
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("observations", type=Path)
    parser.add_argument("summary", type=Path)
    args = parser.parse_args()
    with args.observations.open(encoding="utf-8-sig", newline="") as stream:
        rows = summarize(csv.DictReader(stream))
    if not rows:
        parser.error("Supply at least one sourced observation")
    args.summary.parent.mkdir(parents=True, exist_ok=True)
    with args.summary.open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    main()
