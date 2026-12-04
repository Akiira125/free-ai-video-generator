"""Shared Kokoro synthesis for the legacy renderer and prepared video projects."""

SAMPLE_RATE = 24000


class KokoroNarrator:
    def __init__(self, voice: str):
        from kokoro import KPipeline

        self.voice = voice
        self.pipeline = KPipeline(lang_code="a", repo_id="hexgrad/Kokoro-82M", device="cpu")

    def synthesize(self, text: str):
        import numpy as np

        chunks = [np.asarray(audio) for _, _, audio in self.pipeline(text, voice=self.voice, speed=0.95)
                  if audio is not None and len(audio)]
        if not chunks:
            raise RuntimeError("Kokoro returned no audio")
        return np.concatenate(chunks)
