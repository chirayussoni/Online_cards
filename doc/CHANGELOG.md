# Changelog

Newest first. Record code changes and documentation changes here.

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
