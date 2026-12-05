"""Create original, low-level PCM ambience from an explicit scene timeline."""
from math import isfinite

import numpy as np
import soundfile as sf


FREQUENCIES = {
    "mystery": (49.0, 65.4, 98.0),
    "exploration": (55.0, 82.4, 110.0),
    "discovery": (65.4, 98.0, 130.8),
    "tension": (49.0, 73.4, 103.8),
    "revelation": (65.4, 87.3, 130.8),
    "grief": (43.7, 65.4, 87.3),
    "reflection": (55.0, 82.4, 130.8),
    "conclusion": (55.0, 73.4, 110.0),
}


def _scene_intervals(scenes, duration, rate):
    written = 0
    intervals = []
    end_of_bed = round(duration * rate)
    for scene in scenes:
        start = round(scene["start"] * rate)
        end = round(scene["end"] * rate)
        cue = scene.get("cue", "silence")
        if start < written or start >= end or end > end_of_bed:
            raise ValueError(f"Overlapping or out-of-range sound cue: {scene.get('id', cue)}")
        if cue not in {"silence", "none"} and cue not in FREQUENCIES:
            raise ValueError(f"Unknown sound cue: {cue}")
        intervals.append((start, end, cue))
        written = end
    return intervals


def write_ambience(path, scenes, duration, rate, peak=0.016):
    """Render a quiet bed without changing the existing narration track."""
    if type(rate) is not int or rate < 8000 or not isfinite(duration) or duration <= 0:
        raise ValueError("Supply a finite positive duration and sample rate of at least 8 kHz")
    if not isfinite(peak) or not 0 <= peak <= 0.05:
        raise ValueError("Ambience peak is out of the allowed range")
    intervals = _scene_intervals(scenes, duration, rate)
    written = 0
    with sf.SoundFile(path, "w", samplerate=rate, channels=1, subtype="PCM_24") as stream:
        for start, end, cue in intervals:
            if start > written:
                stream.write(np.zeros(start - written))
            frequencies = FREQUENCIES.get(cue)
            if frequencies is None:
                stream.write(np.zeros(end - start))
            else:
                time = np.arange(end - start) / rate
                ramp = np.clip(np.minimum(time, (end - start) / rate - time) / 1.15, 0, 1)
                envelope = 0.5 - 0.5 * np.cos(np.pi * ramp)
                phase = 0.19 * np.sin(2 * np.pi * 0.14 * time)
                wave = sum(np.sin(2 * np.pi * f * time + phase) for f in frequencies)
                stream.write(peak * envelope * wave / len(frequencies))
            written = end
        stream.write(np.zeros(round(duration * rate) - written))
