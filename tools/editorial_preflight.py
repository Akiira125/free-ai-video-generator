"""Compile a sourced editorial plan and score its readiness before rendering."""
import argparse
from difflib import SequenceMatcher
import json
from math import isfinite
from pathlib import Path
import re


CHECKS = (
    ("hook", 15, "Put a concrete action, object or stakes in the first beat."),
    ("promise", 10, "State what the viewer will discover or learn."),
    ("originality", 8, "Describe and demonstrate the distinct editorial angle."),
    ("density", 8, "Break dense exposition into evidence, action or a pause."),
    ("progression", 12, "Give each beat new information or a consequence."),
    ("visuals", 10, "Specify shots whose subject advances the scene."),
    ("sound", 7, "Assign ambience, silence or a transition for a narrative reason."),
    ("repetition", 7, "Replace repeated passages with new consequences or context."),
    ("pace", 6, "Vary scenes according to their function and remove idle beats."),
    ("coherence", 6, "Make the connection to the previous beat explicit."),
    ("transitions", 4, "Connect scenes through a question, action or piece of evidence."),
    ("payoffs", 7, "Answer the promise or explain what the evidence leaves open."),
)
MOODS = {"none", "mystery", "exploration", "discovery", "tension", "revelation",
         "grief", "reflection", "conclusion"}
MEDIA_RIGHTS = {"public_domain", "commercial_license", "original"}
WORDS = re.compile(r"[\w]+(?:['’-][\w]+)*", re.UNICODE)


def _positive_number(value):
    return type(value) in (float, int) and isfinite(value) and value > 0


def _text(value):
    return isinstance(value, str) and bool(value.strip())


def compile_narrative(plan):
    """Preserve authored scenes and order only when the author supplied dependencies."""
    sources = plan["sources"]
    beats = plan["beats"]
    if not beats:
        raise ValueError("At least one beat is required")
    if any(not _text(plan[field]) for field in ("angle", "promise")):
        raise ValueError("The plan needs an angle and a promise")
    if any(not _text(entry.get("url")) for entry in sources.values()):
        raise ValueError("Each evidence source needs a URL")
    by_id = {}
    for beat in beats:
        key = beat["id"]
        if not _text(key) or key in by_id:
            raise ValueError(f"Missing or duplicate beat identifier: {key!r}")
        by_id[key] = beat
        if not _text(beat.get("narration")) or not _text(beat.get("purpose")):
            raise ValueError(f"{key}: supply narration and a narrative purpose")
        if not _positive_number(beat.get("seconds")):
            raise ValueError(f"{key}: duration must be positive and finite")
        for claim in beat.get("claims", []):
            evidence = claim["sources"]
            if not _text(claim["text"]) or not evidence or set(evidence).difference(sources):
                raise ValueError(f"{key}: claim has missing or unknown source references")

    ordered = []
    completed = set()
    while len(ordered) < len(beats):
        for beat in beats:
            if beat["id"] not in completed and set(beat.get("after", ())) <= completed:
                ordered.append(beat)
                completed.add(beat["id"])
                break
        else:
            remaining = set(by_id) - completed
            raise ValueError(f"Cyclic or unresolved dependencies: {', '.join(sorted(remaining))}")

    open_questions = set()
    closed_questions = set()
    warnings = []
    compiled = []
    offset = 0.0
    visual_signature = None
    prior_narration = {}
    fact_review = plan.get("fact_review")
    if not (isinstance(fact_review, dict) and fact_review.get("status") == "approved"
            and _text(fact_review.get("by"))):
        warnings.append({"beat": None, "issue": "Human verification of narration claims is pending."})

    for beat in ordered:
        key = beat["id"]
        for question in beat.get("opens", []):
            if question not in plan.get("questions", {}) or question in open_questions | closed_questions:
                raise ValueError(f"{key}: unknown or repeated question: {question}")
            open_questions.add(question)
        for question in beat.get("answers", []):
            if question not in open_questions:
                raise ValueError(f"{key}: payoff without a preceding question: {question}")
            open_questions.remove(question)
            closed_questions.add(question)
        tokens = WORDS.findall(beat["narration"].lower())
        for earlier, earlier_tokens in prior_narration.items():
            if len(tokens) >= 8 and SequenceMatcher(None, earlier_tokens, tokens).ratio() >= 0.82:
                warnings.append({"beat": key, "issue": f"Narration closely repeats {earlier}."})
                break
        prior_narration[key] = tokens
        wpm = round(len(tokens) * 60 / beat["seconds"], 1)
        if wpm > plan.get("max_wpm", 170):
            warnings.append({"beat": key, "issue": f"{wpm} words/min in the plan. Add time or simplify."})
        shot = beat.get("shot", {})
        sound = beat.get("sound", {})
        if shot:
            if not _text(shot.get("subject")) or not _text(shot.get("purpose")):
                raise ValueError(f"{key}: give the shot a subject and an editorial purpose")
            if shot.get("rights") not in MEDIA_RIGHTS or not _text(shot.get("credit")):
                raise ValueError(f"{key}: verify commercial permissions and provide credit")
            if shot.get("kind") == "reconstruction" and not _text(shot.get("visible_label")):
                raise ValueError(f"{key}: give the reconstruction an on-screen label")
            signature = (shot.get("asset"), shot.get("subject"), shot.get("camera"))
            if signature == visual_signature:
                warnings.append({"beat": key, "issue": "Consecutive shot repeats the same subject and motion."})
            visual_signature = signature
        else:
            visual_signature = None
            warnings.append({"beat": key, "issue": "Specify a motivated visual composition."})
        if sound:
            if sound.get("mood") not in MOODS or not _text(sound.get("purpose")):
                raise ValueError(f"{key}: use a supported sound mood and explain its purpose")
            if sound.get("asset") and (
                sound.get("rights") not in MEDIA_RIGHTS or not _text(sound.get("credit"))
            ):
                raise ValueError(f"{key}: verify commercial permissions for the sound asset")
        compiled.append({**beat, "start": round(offset, 3), "wpm_estimate": wpm})
        offset += beat["seconds"]

    warnings.extend({"beat": None, "issue": f"Resolve question: {key}."}
                    for key in sorted(open_questions - set(plan.get("carry_questions", []))))
    return {"angle": plan["angle"], "promise": plan["promise"], "sources": sources,
            "seconds": round(offset, 3), "beats": compiled, "warnings": warnings}


def evaluate_retention(ratings):
    """Rate each check 0–4 with evidence. Count missing checks as unassessed."""
    known = {name for name, _, _ in CHECKS}
    if set(ratings) - known:
        raise ValueError("Ratings include an unknown criterion")
    items = []
    coverage = 0
    subtotal = 0.0
    for name, weight, correction in CHECKS:
        item = ratings.get(name)
        if item is None:
            items.append({"criterion": name, "max_points": weight, "points": None,
                          "correction": correction})
            continue
        value = item.get("rating")
        if type(value) is not int or not 0 <= value <= 4 or not _text(item.get("evidence")):
            raise ValueError(f"{name}: rating must be an integer 0–4 with evidence")
        points = weight * value / 4
        coverage += weight
        subtotal += points
        items.append({"criterion": name, "max_points": weight, "points": points,
                      "evidence": item["evidence"], "correction": correction if value < 3 else None})
    return {"metric": "Internal editorial assessment", "coverage": coverage,
            "score_out_of_100": subtotal if coverage == 100 else None,
            "assessed_points": subtotal, "criteria": items}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    plan = json.loads(args.plan.read_text(encoding="utf-8-sig"))
    compiled = compile_narrative(plan)
    report = {"narrative": compiled, "retention": evaluate_retention(plan.get("ratings", {}))}
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
