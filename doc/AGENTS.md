# AGENTS.md: Guide for AI Coding Agents

Read this before changing anything in this repo.

## What this project is

This is a Django 6 app (`love_project` project, `letter` app) for animated digital letters. Senders register, write letters in an editor and share a private link (`/love/<slug>/`). Receivers go through an 8-step journey (`journey.js`). The UI was ported from a Lovable (React) build into plain templates, CSS and JS. Don't reintroduce a JS build step without asking. Read [ARCHITECTURE.md](ARCHITECTURE.md) for the full picture.

## Ground rules

1. **Keep `doc/` up to date.** Any change to models, routes, views, the JS config contract, setup steps, or known issues must update the matching doc in the same change, and add an entry to [CHANGELOG.md](CHANGELOG.md). When you fix an item in [KNOWN_ISSUES.md](KNOWN_ISSUES.md), move it to the "Resolved" section.
2. **Build on the letter models.** New features go on `Letter` and its related models (`LetterMedia`, `LetterReason`, `LetterTimelineEvent`, `LetterQuestion`). `LoveLetterConfig`, `Photo`, `ReasonWhyILoveYou` and `HeartClickCount` are legacy and unused.
3. **Scope every query to the owner.** Anything a logged-in user edits must be fetched with `owner=request.user`. Public pages must filter `status="PUBLISHED"`.
4. **Keep the frontend contract in sync.** If you change `build_journey_config`, update `seed_data.DEMO_LETTER`, `journey.js` and [FRONTEND.md](FRONTEND.md). Build DOM with the `h()` helpers. User-supplied text must never reach `innerHTML`.
5. **Pass data with `json_script`.** Don't use `{{ x|safe }}` to put JSON into templates.
6. **Migrations:** run `makemigrations letter` after model changes and commit the migration. Never edit applied migrations.
7. **Verify** with `.venv/Scripts/python manage.py check` and `.venv/Scripts/python manage.py test letter` before claiming work is done. Django isn't installed in the system Python. Add tests to `letter/tests.py` for new behaviour.
8. **Don't commit** secrets, `media/`, `__pycache__/`, or new SQLite files.

## Where things are

| Need to… | Look in |
|---|---|
| Add or change a route | `letter/urls.py` (namespace `letter`) |
| Change letter data | `letter/models.py`, then a migration, then `letter/forms.py` (`LetterForm.Meta.fields` + `FIELDSETS`), then `build_journey_config` |
| Change what the letter page receives | `build_journey_config` in `letter/views.py` |
| Change the receiver journey | `letter/static/letter/js/journey.js` (one `render*` function per step) + `css/journey.css` |
| Change the editor | `templates/letter/create_letter.html` + `js/editor.js` |
| Change app page styling | `letter/static/letter/css/app.css` |
| Change letter styling tokens/envelope | `letter/static/letter/css/style.css` (tokens in `:root`) |
| Admin | `letter/admin.py` (`Letter` with reason/timeline/question/media inlines; legacy models) |

## Current priorities (as of 2026-12-04)

The Lovable UI is merged on the `ui-upgrade` branch and verified (26 Django tests, 29 browser checks). What remains mostly needs product decisions (see [KNOWN_ISSUES.md](KNOWN_ISSUES.md)): per-type wording across the journey, removing the unused legacy models and old CSS, and a deployment target.
