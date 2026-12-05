from pathlib import Path
import tempfile
import unittest

import numpy as np
import soundfile as sf

from tools.editorial_sound import write_ambience


class SoundTests(unittest.TestCase):
    def test_silence_cue_and_scene_edges_preserve_narration_space(self):
        scenes = [
            {"start": 0, "end": 1, "cue": "silence"},
            {"start": 1, "end": 2, "cue": "mystery"},
        ]
        with tempfile.TemporaryDirectory() as work:
            path = Path(work) / "bed.wav"
            write_ambience(path, scenes, duration=3, rate=8000)
            audio, rate = sf.read(path)
            self.assertEqual((len(audio), rate), (24000, 8000))
            self.assertFalse(np.any(audio[:8000]))
            self.assertTrue(np.any(audio[8000:16000]))
            self.assertLess(float(np.max(np.abs(audio))), 0.016)
            self.assertFalse(np.any(audio[16000:]))

    def test_validates_overlap_before_writing(self):
        scenes = [{"start": 0, "end": 2, "cue": "none"},
                  {"start": 1, "end": 2, "cue": "grief"}]
        with tempfile.TemporaryDirectory() as work:
            path = Path(work) / "bed.wav"
            with self.assertRaisesRegex(ValueError, "Overlapping"):
                write_ambience(path, scenes, duration=2, rate=8000)
            self.assertFalse(path.exists())


if __name__ == "__main__":
    unittest.main()
