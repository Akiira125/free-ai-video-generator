# V2 social scheduling architecture — design only

Status: PROPOSED; no account authorizations or posts made.

## Minimal draft-only queue

Store one JSON document per asset with:
- asset_id, originating_project, content_id, content_hash
- video_path, cover_path, rights_metadata, voice/music attribution
- platform_intents[]: YouTube Shorts, TikTok, Instagram/Facebook Reels
- target aspect ratio, duration, caption, title, thumbnail description, hashtags
- status: generated -> editorial_review -> ready_for_manual_approval -> approved -> queued -> published -> reviewed
- approval_actor, approval_date, platform_account_ref, publication_ref
- campaign_id, source_url with UTM fields, metrics_snapshot, attribution_window
- error_log, retries, provider quota state and original posting consent.

A scheduled publisher must reject any status other than approved; tokens belong only in encrypted platform secrets, never logs or Git. Platform-specific duration, API eligibility, app review, permissions and publishing scopes must be checked at deployment. Draft preparation requires no posting token.

## Candidate services

Mixpost Lite (MIT core), Postiz (AGPL-3.0) and platform official APIs. Their existence does not guarantee app-review acceptance or unlimited publishing. Do not copy their code without preserving legal obligations.

## Analytics

Separate reach and engagement from clickthrough, store visits and actual KDP royalties. Do not attribute book sales simply from views. Attribution requires tracked landing pages and consent-compliant measurement.

## Release gates

Rights confirmed; social account connected and authorized; thumbnail/format preview; explicit user approval; platform API rules verified; reporting/rollback procedure ready.
