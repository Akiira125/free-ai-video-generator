# V2 benchmark log — measured vs not tested

Date: 2026-12-03. Environment: isolated test container, NOT user's ThinkPad. FFmpeg and Pillow installed.

## Local V2 renderer, original Logic Quest puzzle

- pytest: 7 passed (4 short renderer tests and 3 shared-content adapter tests). One of the seven executes a real FFmpeg MP4 rendering pass.
- second sample render: 360 x 640, H.264, 12 fps, exactly 5.000 s, 24,031 bytes, silent, four stages.
- repeat benchmark using /usr/bin/time: elapsed 2.20 s, peak observed RSS 99,308 KB for parent process, excluding potential separate FFmpeg children memory peaks.
- no external API calls, GPU charges, or third-party assets. Output is a technical draft, NOT ready to publish.

## Missing comparison baselines

- Old ACOTAR generator and Short Video Factory use different content/styles; no valid A/B result yet.
- Full resolution 1080 x 1920 and actual target phone playback QA not measured yet.
- Subtitle/voice/music quality and synchronization NOT evaluated.
- Remote Wan, ComfyUI, Nano Banana and platform publishing NOT executed.
- True commercial production cost includes compute infrastructure, labor, energy and model/asset licensing; not currently quantified.

## Next comparable benchmark

Use one original paragraph and one rights-cleared image in two independent renderers at same fps/resolution/duration, then compare timing, peak RSS (all child processes), audio alignment, content fidelity, output size and subjective quality. No new provider expenses without approval.
