# Short Video Factory V2 — technical MVP

Status: experimental draft-only module in feature/ai-video-factory-v2. No replacement of ACOTAR long-form generator.

Prerequisites: Python 3.11+, Pillow, FFmpeg and ffprobe accessible on PATH. pytest optional for tests. The root requirements.txt already includes Pillow.

Generate original Logic Quest example:

    python -m short_factory.render --input examples/logic_quest.json --out output/logic_quest_short.mp4

Low-resolution smoke check:

    python -m short_factory.render --input examples/logic_quest.json --out output/preview.mp4 --width 360 --height 640 --fps 12
    python -m pytest -q tests/test_shorts.py tests/test_shared_content.py

Accepted JSON requires format, title, question, answer, rights_confirmed: true; optional hook, cta, choices, brand, source, durations. Default 1080x1920, 24 fps.

Shared Content Engine bridge accepts source_project, kind, content_id, title, question, answer and rights.status=confirmed plus rights.owner. It cannot independently verify ownership; confirmation must be made by the content owner.

    python -m shared_content.adapter --input path/to/kdp_item.json --out output/kdp_short_spec.json
    python -m short_factory.render --input output/kdp_short_spec.json --out output/kdp_short.mp4

No audio, subtitles, custom image/video backgrounds, timer, transitions or publication automation yet; these are scheduled development tasks. Video files get a .json draft manifest and must be manually reviewed before publishing. The generator does not contact any paid service.
