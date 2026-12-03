"""Convert a rights-verified KDP/Game/Website question into an AVF short draft.

This never uploads, publishes or calls external APIs.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path


VALID_PROJECTS = {"KDP", "GAME", "WEBSITE", "AI_VIDEO"}
KIND_TO_FORMAT = {"logic_quest": "logic_quest", "sudoku": "sudoku", "quiz": "quiz", "math": "math", "riddle": "daily_challenge", "book": "book_promo", "game": "game_promo"}


def convert(item: dict) -> dict:
    if not isinstance(item, dict):
        raise ValueError("Structured content must be a JSON object")
    project = item.get("source_project")
    if project not in VALID_PROJECTS:
        raise ValueError("Unknown source_project")
    kind = item.get("kind")
    if kind not in KIND_TO_FORMAT:
        raise ValueError("Unsupported content kind")
    rights = item.get("rights")
    if not isinstance(rights, dict) or rights.get("status") != "confirmed" or not rights.get("owner"):
        raise ValueError("Explicit rights confirmation and owner required")
    for key in ("content_id", "title", "question", "answer"):
        if not isinstance(item.get(key), str) or not item[key].strip():
            raise ValueError(f"Missing {key}")
    spec = {"format": KIND_TO_FORMAT[kind], "title": item["title"], "question": item["question"], "answer": item["answer"], "hook": item.get("hook", "Can you solve this challenge?"), "cta": item.get("cta", "Discover more puzzles!"), "brand": item.get("brand", "AI Video Factory"), "rights_confirmed": True, "source": f"{project}:{item['content_id']}", "source_rights_owner": rights["owner"], "review_status": "draft_review_required"}
    if "choices" in item:
        if not isinstance(item["choices"], list) or not 1 <= len(item["choices"]) <= 4 or any(not isinstance(x, str) or not x.strip() for x in item["choices"]):
            raise ValueError("choices must be a list of 1-4 non-empty strings")
        spec["choices"] = item["choices"]
    if "durations" in item:
        spec["durations"] = item["durations"]
    return spec


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    spec = convert(json.loads(args.input.read_text(encoding="utf-8")))
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(spec, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Draft short specification written: {args.out}")


if __name__ == "__main__":
    main()
