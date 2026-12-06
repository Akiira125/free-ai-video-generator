import unittest

from tools.cinematic_timeline import schedule


class TimelineTests(unittest.TestCase):
    def test_exact_runtime_and_measured_speech(self):
        shots = schedule([801, 1000, 2901], [1, 2, 1], 120, 800)
        self.assertEqual(shots[-1].end, 120 * 800)
        self.assertEqual([shot.speech_end - shot.speech_start for shot in shots], [801, 1000, 2901])
        self.assertEqual([shot.start for shot in shots[1:]], [shot.end for shot in shots[:-1]])
        self.assertTrue(all(shot.end % 800 == 0 for shot in shots))

    def test_overrun_never_truncates(self):
        with self.assertRaisesRegex(ValueError, "exceeds"):
            schedule([24000], [1], 20, 800)

    def test_missing_or_invalid_segment(self):
        for counts, weights in [([], []), ([1], []), ([0], [1]), ([1], [0])]:
            with self.subTest(counts=counts, weights=weights), self.assertRaises(ValueError):
                schedule(counts, weights, 100, 800)


if __name__ == "__main__":
    unittest.main()
