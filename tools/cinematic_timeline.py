"""Fit narrated shots to an exact runtime using synthesized sample counts."""
from dataclasses import dataclass
from math import ceil


@dataclass(frozen=True)
class Shot:
    start: int
    end: int
    speech_start: int
    speech_end: int


def schedule(sample_counts, weights, target_frames, frame_samples):
    if not sample_counts or len(sample_counts) != len(weights):
        raise ValueError("Provide one weight per measured narration segment")
    if min(sample_counts) <= 0 or min(weights) <= 0 or frame_samples <= 0:
        raise ValueError("Measured speech, weights and frame size must be positive")
    lead = 4 * frame_samples
    minimum = [ceil((count + lead) / frame_samples) + 6 for count in sample_counts]
    spare = target_frames - sum(minimum)
    if spare < 0:
        raise ValueError("Narration exceeds the runtime at the requested speed")
    shots = []
    elapsed = previous_share = 0
    for index, (frames, samples) in enumerate(zip(minimum, sample_counts, strict=True)):
        share = spare * sum(weights[:index + 1]) // sum(weights)
        end = elapsed + (frames + share - previous_share) * frame_samples
        shots.append(Shot(elapsed, end, elapsed + lead, elapsed + lead + samples))
        elapsed, previous_share = end, share
    return shots
