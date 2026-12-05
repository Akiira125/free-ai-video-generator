# Commercial launch V3

The channel covers history and mysteries in English. A documentary targets 40 minutes with a 30-minute minimum. Use original narration, identify reconstructions, and distinguish documented facts from hypotheses. The closed ACOTAR experiment stays out of commercial work.

## Rendering and clips

The development branch contains the Video Factory V3 GitHub Actions workflow for Ubuntu and Python 3.11. It installs MoneyPrinterTurbo v1.3.11 and ClipForge in separate environments. The renderer uses MoneyPrinterTurbo's local video-project module to assemble prepared clips and narration in manifest order. It reads no paid-provider credentials and requires FFmpeg and FFprobe. ClipForge uses CPU, Faster Whisper Small, and its keyless scoring and metadata. After processing, the review bundle requires six 1080 × 1920 clips with speech audio, timed captions, and a measured duration of 30–60 seconds. Draft metadata identifies the target social platforms. Uploads stay disabled.

A development push affecting the pipeline runs the synthetic lighthouse fixture unless a production manifest is present at `projects/history_mystery/manifest.json`. The fixture uses synthetic speech and is for engineering checks. The production path accepts the upstream [local video project manifest](https://github.com/harry0703/MoneyPrinterTurbo/blob/v1.3.11/docs/video-projects.md). List scenes in chapter order and place footage and optional sound files beside the manifest. Each narrated scene can supply `audio` or leave that field absent to synthesize its `narration` with the English Kokoro `af_heart` voice on CPU. Supply only licensed production assets. GitHub Actions retains the review artifact for seven days.

## Verified technical run

[GitHub Actions run 47337991580](https://github.com/Akiira125/free-ai-video-generator/actions/runs/47337991580) passed on Ubuntu. FFprobe measured the MoneyPrinterTurbo fixture at 337.78 seconds. ClipForge used Faster Whisper on CPU and generated six 1080 × 1920 MP4s spanning 30.267 to 37.000 seconds, with audio, burned captions, SRT files and draft social metadata.

The fixture uses synthetic speech and static test footage. It exercises the renderer and clip pipeline. It leaves Kokoro playback quality, adaptive framing on archival footage, narrative relevance and full documentary runtime for a production run.

## Franklin opening review

The Franklin workflow renders the first scenes of the actual English documentary. It requires Kokoro af_heart at speed 0.95 and preserves the earlier project settings for narration processing. The archival sources and planned edits live in [the opening script and shot list](../projects/franklin/opening.json). Each shot has a slow eased camera move and its length comes from its Kokoro audio. MoneyPrinterTurbo packages the 1920 × 1080 opening with original quiet ambience. ClipForge extracts one vertical draft, transcribes the existing audio with Faster Whisper and burns captions.

[Verified Franklin run 47345010249](https://github.com/Akiira125/free-ai-video-generator/actions/runs/47345010249) exported a 138.45-second horizontal opening and a 35.70-second vertical excerpt. After aligning both tracks to their source timelines, all six waveform comparisons measured 0 ms offset at the checked points. All 28 vertical caption cues fall inside the video.

The review checks 120–180 seconds of Full HD video, matching stream durations, six voiced waveform samples across the original and the two exports, and caption cues within the vertical runtime. Reviewers must listen to the opening before the 40-minute render is authorized. The [production dossier](../projects/franklin/production-dossier.md) holds research, the full-film storyboard, draft narration and metadata. No release is scheduled.

## Commercial acceptance

The prepared-media workflow starts after research, scripting and sourcing. A launch candidate also needs a source ledger, footage that supports the narration, long-form captions, a thumbnail, title and description, a rights review and an editorial review of the short excerpts in context. Play back the complete film to verify duration, intelligibility, pacing, visuals, music and caption sync. Reviewers approve publication on the intended account before any YouTube upload.

## V3.2 commercial production

Lost Index is the approved display name. The requested handle is `@lostindexhistory`. History & Mysteries is the single active commercial profile. The generic camera filter and distribution queue accept other production profiles in the future. Their code does not start another channel.

The legacy FFmpeg `zoompan` path turned each fractional camera position and zoom window into an integer crop. With chroma-subsampled input, it also aligned coordinates to the chroma sampling grid. Fractional moves now use an eased corner transform in a full-resolution, 4:4:4 intermediate, evaluated for each frame. Labels are composited after the moving image. The old and new filter paths were exercised on the same extracted Franklin frame. For the steady central portion of the zoom, the maximum frame-to-frame brightness delta relative to its mean fell from 1.369 to 1.190 in this small-frame comparison. All three new trajectories returned their requested frame counts. [FFmpeg zoompan implementation](https://ffmpeg.org/doxygen/trunk/vf__zoompan_8c_source.html) · [FFmpeg perspective filter](https://ffmpeg.org/ffmpeg-filters.html#perspective)

[Opening with the revised camera](https://github.com/Akiira125/free-ai-video-generator/actions/runs/47353910891#artifacts) reused the approved narration and measured 138.45 seconds. Both formats returned zero audio offset at the checked points.

The [Franklin feature script](../projects/franklin/feature-script.txt) builds into 61 scenes across nine chapters. The [chapter workflow](../.github/workflows/franklin-chapters.yml) renders each chapter through MoneyPrinterTurbo and joins the same-frame-rate results with the continuous Kokoro track. ClipForge then selects one editorial excerpt from each of six distinct chapters and reuses the full transcription for the English subtitles. Full-length and short-form reviews are required before approving distribution.

[Lost Index assets and launch notes](../projects/history-mysteries/launch.md) hold the brand screening, page bios and no-subscription distribution route. Connect accounts only once the destination identities are confirmed. The offline queue records approvals and existing platform references before placing new posts.
