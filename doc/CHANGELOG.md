# Changelog

Newest first. Record code changes and documentation changes here.

## 2026-12-04 (Memories collage, round 3)
- The collage fills the screen. A row layout is computed from each item's real aspect ratio and a random size weight, and the arrangement that best fits the visible space is picked. It uses the full width (the step is no longer capped at 1100 px), keeps a minimum tile size (phones scroll for many items), and re-lays out on resize.
- Checked with 6 and 14 items on phone, tablet and a 1920 px laptop: 96–100% of the width used, every tile a different size, no sideways scroll. The full Playwright run passes 108/108.

## 2026-12-04 (Memories collage, round 2)
- The collage now uses random tile sizes (a flex layout with per-tile random widths) instead of equal columns.
- Removed the play badges from videos. Videos play on their own whenever any part is visible.
- Tapping a photo or video zooms it in place (video with sound, song paused). Tapping anywhere else zooms it back out. This replaces the separate full-screen viewer.
- `.jr-step`'s entrance animation no longer lingers (`backwards` fill), so the zoom backdrop can cover the whole screen.
- Playwright: 108 checks on phone, tablet and laptop, no JS errors.

## 2026-12-04 (Memories collage)
- New **Memories** step before the final card: a card that floats away into a scattered polaroid collage of every photo and video, using the sender's real aspect ratios, a random tilt and a staggered drop-in. Videos are muted, loop, and play only while visible. Tapping opens a full-screen viewer (video with sound; the background song pauses and resumes).
- `build_journey_config`: `photos` and `video` replaced by `memories` (all photos and videos) and `memoriesTitle`. Several videos per letter are now used.
- Final card no longer repeats the photos and video. The editor field "Video heading" is now "Memories heading"; the section is renamed "Music & memories".
- Editor media list shows plain file names (`LetterMedia.filename`).
- Tests: 27 Django tests. Playwright: 87 checks across phone (390 px), tablet (820 px) and laptop (1366 px), covering no sideways scroll on every step and app page, collage behaviour and the viewer, with no JS errors.

## 2026-12-04 (Render deployment prep)
- `requirements.txt`: added `dj-database-url`, `psycopg[binary]`, `gunicorn`, `whitenoise`, `django-storages[s3]`.
- Settings: `DATABASE_URL` (Neon) with a SQLite fallback; WhiteNoise compressed and hashed static files when `DEBUG` is off; optional S3-compatible bucket for uploads (`AWS_*` env vars, private, signed links); `RENDER_EXTERNAL_HOSTNAME` added to `ALLOWED_HOSTS` and `CSRF_TRUSTED_ORIGINS`; HTTPS-only cookies and a proxy SSL header in production.
- `urls.py`: serves `/media/` itself when no bucket is configured.
- New `build.sh` (Render build) and `.python-version`.
- Verified in production mode locally: `check --deploy`, `collectstatic`, pages and hashed static files return 200, and the bucket settings produce signed URLs. 26 tests pass.

## 2026-12-04 (Lovable UI merge, branch `ui-upgrade`)
- Studied the Lovable export (`lovable-ui.zip`): a full React + Supabase rewrite. Ported its UI into Django without Supabase or a JS build step.
- **Receiver journey** (`journey.html`, `journey.js`, `journey.css`) replaces the long-scroll page. The steps are welcome, love/forgive question (per type), envelope and typed letter, reasons, heart challenge, story, Q&A, and a final screen with the live counter, photo captions and video heading.
- **Data:** migration `0004_journey_content` adds `welcome_heading`, `welcome_intro`, `heart_target`, `final_heading`, `final_message` to `Letter`, plus the `LetterTimelineEvent` and `LetterQuestion` models. `LetterReason.description` is now optional. Admin inlines added.
- **Editor:** Lovable's sections, list editors with add/remove/reorder for reasons, timeline and questions (JSON hidden fields validated in `LetterForm`), and a media manager with thumbnails. Media type defaults to Photo.
- **App pages:** new `app.css` (Lovable's shadcn look), landing page at `/`, sample letter at `/demo/`, restyled sign-in, register and dashboard (Copy link, delete confirmation dialog), toasts for messages, inline favicon.
- **Removed:** `index.html`, `public_letter.html`, `script.js`, the global `/api/heart-click/` endpoint and `LetterReasonFormSet`.
- Tests: 26 Django tests. A 29-check Playwright run (Brave) covers the sender flow, every journey step, Sorry and Birthday letters, and the phone layout, with no JS errors.
- `.gitignore`: `lovable-ui.zip`.
- **Docs:** README, PROJECT_STRUCTURE, ARCHITECTURE, API_REFERENCE and FRONTEND rewritten; DEVELOPMENT, AGENTS, KNOWN_ISSUES and CHANGELOG updated.

## 2026-12-02 (letter types)
- The letter form is grouped into sections with clearer labels and help text. The date field is relabelled per letter type and hidden for Sorry.
- The public letter config now includes `letterType`. The counter section is type-aware (birthday countdown, time together, since/until) and is hidden when there's no date or for Sorry, which also fixes the `NaN` display.
- `video_title` is now used as the video card heading. The empty video card is hidden instead of showing developer text. The song title falls back to "Our Song".
- Tests: 21 (added type-in-config and form-sections tests).

## 2026-12-02 (fixes)
- **App boots and works end to end.** Rewrote `letter/urls.py` with routes for every view. Added `heart_click`, `toggle_publish`, `delete_letter`, and `delete_letter_media`. Owners can preview drafts.
- Fixed the unclosed HTML comment in `index.html` and `public_letter.html` that disabled all page JavaScript. Removed the duplicate `script.js` include.
- Closed the stored XSS in `script.js` (`escapeHtml` / `escapeHtmlAllowSpan`). Both views now use `json_script`.
- Added a reasons formset and a media upload/list UI to the letter editor, plus `base_app.html` for app pages with a logout button.
- Registered `Letter`, `LetterMedia`, and `LetterReason` in admin.
- Moved seed data and milestones to `letter/seed_data.py`. Atomic `F()` heart increments.
- Settings: `SECRET_KEY`, `DEBUG`, and `ALLOWED_HOSTS` come from the environment.
- `.gitignore` re-saved as UTF-8 (with `.venv/`). Committed `.pyc` files untracked. The run scripts use `.venv`, run `migrate`, and no longer print the admin password.
- Added 19 tests. Root README now points to `doc/`.
- **Docs:** updated all of `doc/` to match.

## 2026-12-02
- **Docs:** Created the `doc/` folder with README, PROJECT_STRUCTURE, ARCHITECTURE, API_REFERENCE, FRONTEND, DEVELOPMENT, AGENTS, KNOWN_ISSUES, and CHANGELOG, based on a full read of the codebase at commit `e3a0527`.
- `e3a0527`: Trimmed the root `README.md` down to its title.

## 2026-12-01
- `fbb1a50`: Initial commit. Contains the legacy single-letter app plus phase 1 of the multi-user platform (`Letter`, `LetterMedia`, `LetterReason` models, migrations 0002–0003, auth, dashboard, create/edit, media upload, and public letter views). Routing for phase 1 is incomplete.

## Before version control (from migration timestamps)
- 2026-11-24: Migrations `0002_letter_lettermedia` and `0003_letterreason` (multi-user phase 1). Snapshot `db_backup_before_phase1.sqlite3` taken.
- 2026-11-03: Migration `0001_initial`: legacy single-letter models.
