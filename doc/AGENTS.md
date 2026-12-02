# AGENTS.md: Guide for AI Coding Agents

Read this before changing anything in this repo.

## What this project is

This is a Django 6 app (`love_project` project, `letter` app) for animated digital letters. It has a **legacy single-letter site** (admin-edited singletons, `/`) and a working **multi-user platform** (registration, dashboard, per-letter public link `/love/<slug>/`). New work goes on the multi-user side. Read [ARCHITECTURE.md](ARCHITECTURE.md) for the full picture.

## Ground rules

1. **Keep `doc/` up to date.** Any change to models, routes, views, the JS config contract, setup steps, or known issues must update the matching doc in the same change, and add an entry to [CHANGELOG.md](CHANGELOG.md). When you fix an item in [KNOWN_ISSUES.md](KNOWN_ISSUES.md), move it to the "Resolved" section.
2. **Build on the multi-user models.** New features go on `Letter`, `LetterMedia`, and `LetterReason`. Don't extend `LoveLetterConfig`, `Photo`, `ReasonWhyILoveYou`, or `HeartClickCount`. Those are legacy.
3. **Scope every query to the owner.** Anything a logged-in user edits must be fetched with `owner=request.user`. Public pages must filter `status="PUBLISHED"`.
4. **Keep the frontend contract in sync.** If you change `config_dict` in a view, check `script.js` and [FRONTEND.md](FRONTEND.md). User-supplied text must never reach `innerHTML` without `escapeHtml()`.
5. **Pass data with `json_script`.** Don't use `{{ x|safe }}` to put JSON into templates.
6. **Migrations:** run `makemigrations letter` after model changes and commit the migration. Never edit applied migrations.
7. **Verify** with `.venv/Scripts/python manage.py check` and `.venv/Scripts/python manage.py test letter` before claiming work is done. Django isn't installed in the system Python. Add tests to `letter/tests.py` for new behaviour.
8. **Don't commit** secrets, `media/`, `__pycache__/`, or new SQLite files.

## Where things are

| Need to… | Look in |
|---|---|
| Add or change a route | `letter/urls.py` (namespace `letter`) |
| Change letter data | `letter/models.py`, then a migration, then `letter/forms.py` (`LetterForm.fields`) |
| Change what the public page receives | `public_letter` in `letter/views.py` |
| Change page behaviour | `letter/static/letter/js/script.js` (numbered sections) |
| Change styling | `letter/static/letter/css/style.css` (tokens in `:root`) |
| Admin | `letter/admin.py` (legacy models plus `Letter` with reason/media inlines) |

## Current priorities (as of 2026-12-02)

The app works end to end. What remains needs product decisions from the owner (see [KNOWN_ISSUES.md](KNOWN_ISSUES.md)): admin password rotation, whether to keep the committed DBs, the visual design of the app pages, letter themes (`template_key`), and a deployment target. Smaller open gaps are upload content verification and heart rate limiting.
