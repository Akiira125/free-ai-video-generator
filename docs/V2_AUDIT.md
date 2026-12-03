# AI Video Factory V2 — Verified baseline audit

Audit date: 2026-12-03. Source main commit: 1c5f5e31993b0431d5e32bbe56882b2655e027e5. Technical audit; NOT a release approval.

## Confirmed existing structure

- Five workflows: generate-video, camera-test, narration-ab, vision-review, voice-test.
- Main code: generate_video.py, media_sources.py, director.py, camera_motion.py.
- ACOTAR: eight pilot illustrations under assets/scenes/, a part_01 script and storyboard.json marked editorial draft with pending references.
- Manual/Wikimedia/Cloudflare/Pixabay/hybrid/Pollinations source modes.
- Edge TTS with word boundaries, optional Kokoro TTS with scene cuts.
- FFmpeg Ken Burns and source credit JSON, optional background music.
- Character registry with Tamlin beast and fae forms.
- Last observed successful full generation workflow: run 46017940892, Nov 27 2026, about 5m37s job execution. This is not a content quality verdict.
- main was 62 commits ahead of backup-v1 at audit time. Never modify these branches for preliminary V2 work.

## Technical gaps and risks

1. README reflects older architecture; captions are advertised but not burned into the main rendering path.
2. Legacy narrator rig is present but not called in the current main rendering path. Keep final ACOTAR narration without an avatar.
3. requirements.txt only lists edge-tts, requests and Pillow. Kokoro, torch and soundfile are installed in the workflow separately.
4. Image QA only checks image decoding, size and contrast. Its return data explicitly says semantic_review: not performed.
5. ACOTAR character references still marked unverified; Tamlin fae lacks a reference.
6. ACOTAR part_01 assets directory currently contains only .gitkeep. Do not assume the images ZIP has reached git.
7. Kokoro uses scene-level audio cuts, but lacks independent final-soundtrack alignment QA.
8. Video assets chosen from stock providers need a relevance review, attribution tracking and license controls.
9. No social publication workflow found. Require human approvals before any posting.
10. A successful CI job is not proof of correct story visuals, acceptable audio mix or publishing rights.

## Prioritized integration

P0: Finish first ACOTAR block with confirmed images, female narration and no avatar, plus editorial/rights QA.
P1: Offline independent 9:16 Short Video Factory from structured JSON; draft-only output.
P1: Per-scene mapping and technical manifest validation.
P2: TTS/captions, timer overlays, audio balance and short-video templates.
P2: Shared Content Engine schema for KDP puzzles, with provenance and rights fields.
P3: Draft-only social scheduling and sanctioned provider APIs after authorization.
P4: Optional GPU/paid image and video adapters with dry-run budget limits.

## First implemented prototype

- short_factory/render.py, examples/logic_quest.json, tests/test_shorts.py.
- Pillow and FFmpeg only; 4 stages: hook, question, answer reveal, CTA.
- No network calls, no narration/music, and no publishing automation.
- Supports a shared layout contract for quiz, sudoku, logic_quest, four_pics, math, daily_challenge, book_promo, game_promo, long_excerpt; individual polished layouts are not yet implemented.
- Local proof: 4 pytest tests passed, including a real vertical MP4 smoke test at 160x288, 5 fps; separate 5s 360x640 sample rendered. Not yet independently verified in GitHub CI.
- Rendering 1080x1920, mobile readability, spoken narration, video QA and rights audits remain pending.
- No paid API charges. CPU time and energy were used but not metered.

## Acceptance gates

Keep all final content as draft until technical validation, story relevance checks, confirmed voice/music/image rights and human editorial approval. Do not merge V2 into main without test evidence.
