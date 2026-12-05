# History & Mysteries commercial launch

The approved identity is Lost Index. The public-name check found [The Lost Index on YouTube](https://www.youtube.com/channel/UCFBCzxiwF2XmNDlzxyJKVDg) and [Lost Index in music](https://linktr.ee/lost_index). `@lostindexhistory` is the proposed qualified handle. Creation screens provide the authoritative handle check.

| Candidate | Proposed handle | Public screening |
|---|---|---|
| The Unwritten Margin | @unwrittenmargin | No matching indexed channel surfaced |
| Lost Clues Index | @lostcluesindex | No matching indexed channel surfaced |
| The Unquiet Ledger | @unquietledger | Close wording in horror audio |
| Footnotes of the Unknown | @footnotesoftheunknown | Similar history podcasts |
| Margins of the Past | @marginsofthepast | Similar history editorial titles |
| The Unfinished Dossier | @unfinisheddossier | Similar true-crime title |
| Where the Record Ends | @wheretherecordends | Phrase used in existing audio branding |
| The Evidence Lantern | @evidencelantern | Adjacent history podcast Lantern & Ledger |
| The Unanswered Archive | @unansweredarchive | Similar documentary and podcast names |
| Past Under Review | @pastunderreview | Wording appears in published channel ideas |

[Timeline](https://www.youtube.com/@TimelineChannel) is the benchmark for a broad documentary catalogue. [Fall of Civilizations](https://fallofcivilizationspodcast.com/) shows how longer audio-led histories can retain an episode identity. [History Mysteries](https://www.youtube.com/@HistoryMysteriesOfficial) is a closer topical comparison. The first release uses a named source, recognisable archive, and a specific unanswered question in its packaging.

Use dark ink, warm paper, brass and muted slate. DejaVu Serif is the display type and DejaVu Sans handles small labels. Keep names and titles in the central banner safe area. The icon is a file tab, square-framed for circular cropping. Use one dominant archival image and one short headline on a thumbnail.

## Distribution at zero additional subscription cost

Postiz's self-hosted release is AGPL-3.0. Its reference Compose configuration adds PostgreSQL, Redis and Temporal to the application. This machine's Docker CLI could not connect to its Docker Desktop Linux daemon. Automated cross-platform publication would also require an available host, persistent data, approved OAuth applications and a publicly reachable verified media URL for TikTok. Provider approval and developer-app audits still apply with a self-hosted scheduler. [Postiz licence](https://github.com/gitroomhq/postiz-app) · [Compose installation](https://docs.postiz.com/self-host/installation/docker-compose) · [TikTok requirements](https://docs.postiz.com/self-host/providers/tiktok)

For the first release, use YouTube Studio for the full documentary and Shorts, Meta Business Suite for the Facebook Page and eligible Instagram professional account, and TikTok Studio for TikTok. Keep first-party drafts and handle schedules after the final approval. Each published item gets a stable key built from the brand, platform and media digest. Record drafts and scheduled posts before creating another, then record the live URL separately after verifying playback. Log views, watch time, average view duration and meaningful engagement separately for each platform at 24 hours and at 7 days.

| Relative day | Release |
|---|---|
| 0 | Full documentary and its English subtitles on YouTube |
| 1 | Short on the two ships |
| 3 | Short on Beechey Island |
| 5 | Short about the ships becoming icebound |
| 7 | Short on the margin entry |
| 9 | Short on Inuit testimony |
| 11 | Short on the two wrecks |

Use metadata and verified clip titles from the rendered release package. Attach the long-form YouTube video as a related video to each Shorts upload where the channel supports it. Use the profile link or platform-appropriate caption for the other networks. Reserve one profile set for History & Mysteries. Publication stays behind final review.

## Accounts and release records

The approved display name is **Lost Index**. The requested handle is **@lostindexhistory**. The platform registration screen determines whether it can be reserved. Create a distinct YouTube channel under the existing Google account, then verify the channel shown in Studio before storing drafts. Use the same display name on the Meta Page, Instagram professional profile and TikTok account. Keep their sign-in and account recovery under the user’s control. [YouTube account setup](https://support.google.com/youtube/answer/1646861) · [Meta account connection](https://business-auth.facebook.com/business/tools/meta-business-suite/get-started)

The local publication queue uses SQLite and accepts a verified review package, a release timestamp with timezone, and a brand profile recorded in the package. Its per-platform media hashes guard against duplicate draft creation. Draft approval, first-party schedule references, confirmed publication URLs, and measurements are separate recorded events. A first-party post can be recorded as live only after its approved review copy is linked to a confirmed public page.

```sh
python tools/publication_queue.py release-state.sqlite prepare /path/to/review --release-at 2026-12-10T18:00+01:00
python tools/publication_queue.py release-state.sqlite list
```

The example timestamp shows the expected input format. The final launch date comes from user approval. [YouTube scheduling](https://support.google.com/youtube/answer/1270709) · [Meta publishing tools](https://business-auth.facebook.com/business/tools/meta-business-suite)
