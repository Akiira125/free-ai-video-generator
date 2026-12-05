from copy import deepcopy
from io import BytesIO
from pathlib import Path
import tempfile
import unittest

from tools.editorial_preflight import CHECKS, compile_narrative, evaluate_retention
from tools.clipforge_drafts import load_editorial_windows, select_editorial_candidates
from tools.competitive_summary import summarize
from tools.youtube_public_snapshot import fetch_collection


def example():
    return {
        "angle": "Who changed the course of the search?",
        "promise": "Follow one recovered record and its limits.",
        "questions": {"record": "What did the record add?"},
        "sources": {"archive": {"url": "https://example.org/archive"}},
        "beats": [
            {"id": "discover", "narration": "A record survived.", "purpose": "hook",
             "seconds": 2, "opens": ["record"],
             "claims": [{"text": "A record survived.", "sources": ["archive"]}]},
            {"id": "payoff", "narration": "The record changed the search.", "purpose": "answer",
             "seconds": 5, "answers": ["record"], "after": ["discover"]},
        ],
    }


class NarrativeTests(unittest.TestCase):
    def test_orders_authored_dependencies_without_mutating_input(self):
        plan = example()
        plan["beats"].reverse()
        original = deepcopy(plan)
        result = compile_narrative(plan)
        self.assertEqual(original, plan)
        self.assertEqual([beat["id"] for beat in result["beats"]], ["discover", "payoff"])
        self.assertEqual([beat["start"] for beat in result["beats"]], [0, 2])

    def test_rejects_cyclic_dependencies(self):
        plan = example()
        plan["beats"][0]["after"] = ["payoff"]
        with self.assertRaisesRegex(ValueError, "Cyclic"):
            compile_narrative(plan)

    def test_rejects_unknown_evidence(self):
        plan = example()
        plan["sources"].clear()
        with self.assertRaisesRegex(ValueError, "unknown source"):
            compile_narrative(plan)

    def test_reconstruction_must_be_labelled(self):
        plan = example()
        plan["beats"][0]["shot"] = {"kind": "reconstruction", "subject": "Ship",
                                      "purpose": "Orient", "rights": "original", "credit": "Studio"}
        with self.assertRaisesRegex(ValueError, "on-screen label"):
            compile_narrative(plan)

    def test_partial_score_is_unavailable(self):
        report = evaluate_retention({"hook": {"rating": 3, "evidence": "Action at 00:01"}})
        self.assertEqual(report["coverage"], 15)
        self.assertIsNone(report["score_out_of_100"])

    def test_complete_scoring_has_a_hundred_point_scale(self):
        ratings = {name: {"rating": 4, "evidence": "Test observation"} for name, *_ in CHECKS}
        self.assertEqual(evaluate_retention(ratings)["score_out_of_100"], 100)

    def test_missing_payoff_produces_a_correction(self):
        plan = example()
        plan["beats"][1]["answers"] = []
        self.assertTrue(any("Resolve question: record" in item["issue"]
                            for item in compile_narrative(plan)["warnings"]))

    def test_sound_permissions_are_required_for_a_downloaded_asset(self):
        plan = example()
        plan["beats"][0]["sound"] = {"mood": "mystery", "purpose": "Reveal", "asset": "bed.wav"}
        with self.assertRaisesRegex(ValueError, "sound asset"):
            compile_narrative(plan)


class CompetitiveTests(unittest.TestCase):
    def test_excludes_shorts_and_unknown_counts_from_long_sample(self):
        base = {"channel": "Example", "format": "long", "views": "120",
                "published": "2026-11-24", "observed_on": "2026-12-04",
                "video_url": "https://example.org/1", "source": "https://example.org"}
        rows = [base, {**base, "format": "short", "video_url": "https://example.org/2"},
                {**base, "views": "", "video_url": "https://example.org/3"}]
        report, = summarize(rows)
        self.assertEqual(report["long_sample_n"], 1)
        self.assertEqual(report["median_sample_lifetime_views_per_day"], 12)

    def test_rejects_duplicate_rows(self):
        row = {"channel": "Example", "format": "short", "observed_on": "2026-12-04",
               "video_url": "https://example.org/1", "source": "https://example.org"}
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            summarize([row, row])


class SnapshotTests(unittest.TestCase):
    def test_partial_response_preserves_missing_id_and_public_value(self):
        def opener(request, timeout):
            self.assertTrue(request.full_url.startswith("https://www.googleapis.com/youtube/v3/videos?"))
            self.assertEqual(timeout, 30)
            return BytesIO(b'{"items":[{"id":"abcdefghijk","snippet":{"title":"Trial"},'
                           b'"statistics":{"viewCount":"120"}}]}')

        collection = fetch_collection("videos", ["abcdefghijk", "12345678901"], "test", opener)
        self.assertEqual(collection["items"]["abcdefghijk"]["statistics"]["viewCount"], "120")
        self.assertEqual(collection["unreturned_ids"], ["12345678901"])
        self.assertNotIn("test", str(collection))

    def test_invalid_id_is_rejected_before_fetching(self):
        with self.assertRaisesRegex(ValueError, "valid public resource IDs"):
            fetch_collection("videos", ["invalid"], "test")



class ClipEditorialTests(unittest.TestCase):
    def test_selects_an_opening_that_can_stand_alone(self):
        windows = [{"id": "letter", "start": 10, "last_start": 13, "end": 48}]
        candidates = [
            {"start": 14, "end": 46}, {"start": 12, "end": 48}, {"start": 10, "end": 45},
        ]
        self.assertEqual(select_editorial_candidates(candidates, windows), [candidates[1]])

    def test_window_does_not_silently_change_the_promise(self):
        with self.assertRaisesRegex(RuntimeError, "letter"):
            select_editorial_candidates([{"start": 15, "end": 45}], [
                {"id": "letter", "start": 10, "last_start": 13, "end": 48},
            ])

    def test_rejects_repeated_ranges(self):
        with tempfile.TemporaryDirectory() as work:
            path = Path(work) / "windows.json"
            path.write_text(
                '[{"id":"a","start":0,"last_start":3,"end":35},'
                '{"id":"b","start":30,"last_start":33,"end":70}]', encoding="utf-8",
            )
            with self.assertRaisesRegex(ValueError, "Overlapping"):
                load_editorial_windows(path, count=2)


if __name__ == "__main__":
    unittest.main()
