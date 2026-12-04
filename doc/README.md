# Online Cards — Digital Letters

A Django web app for writing animated, personal letters and sharing each one through a private link (`/love/<slug>/`). Anyone can register, write a letter of a chosen type (love, sorry, birthday, anniversary, other), add photos, a song and a video, and publish it.

The person who receives the link goes through a step-by-step **journey**:

1. A welcome card that types out its greeting
2. A playful question: "Do you love me?" for love and anniversary letters, "Do you forgive me?" for sorry letters
3. A wax-sealed envelope that opens and types out the letter
4. "Reasons" flip cards
5. A heart they tap to fill
6. An "Our Story" timeline
7. Quiz questions
8. **Memories**: a card that floats away into a scattered polaroid collage of every photo and video (videos play silently; tap any item to see it full screen, with sound)
9. A final card with a live counter

Steps with no content are skipped.

The UI was designed in Lovable and ported into this Django app as plain templates, CSS and JavaScript (the `ui-upgrade` branch).

> **Current state (2026-12-04):** the app works end to end on the `ui-upgrade` branch. 27 Django tests pass. Browser runs (29 checks for the sender flow, all steps, Sorry and Birthday letters; 87 checks for Memories and responsiveness on phone, tablet and laptop) pass with no JavaScript errors. Open items are in [KNOWN_ISSUES.md](KNOWN_ISSUES.md).

## Documentation index

| Doc | What it covers |
|---|---|
| [PROJECT_STRUCTURE.md](PROJECT_STRUCTURE.md) | Every file and folder and what it does |
| [ARCHITECTURE.md](ARCHITECTURE.md) | How the pieces fit: data models, the journey, request lifecycle |
| [API_REFERENCE.md](API_REFERENCE.md) | URL routes and JSON endpoints |
| [FRONTEND.md](FRONTEND.md) | Templates, the journey config contract, JavaScript and CSS |
| [DEVELOPMENT.md](DEVELOPMENT.md) | Setup, running, migrations, testing |
| [AGENTS.md](AGENTS.md) | Rules and context for AI coding agents working in this repo |
| [KNOWN_ISSUES.md](KNOWN_ISSUES.md) | Open gaps and decisions, plus what's been fixed |
| [CHANGELOG.md](CHANGELOG.md) | History of changes, including documentation updates |

## Tech stack

- **Backend:** Python 3.13, Django 6.1 (`requirements.txt` pins `django>=6.0`)
- **Database:** SQLite locally (`db.sqlite3`, not committed); Postgres (Neon) in production via `DATABASE_URL`
- **Hosting:** Render (gunicorn + WhiteNoise), uploads in an S3-compatible bucket. See [DEVELOPMENT.md](DEVELOPMENT.md#deployment-render--neon--s3-compatible-bucket)
- **Frontend:** Django templates, vanilla JavaScript (`journey.js` for the letter, `editor.js` for the editor), hand-written CSS (`style.css` + `journey.css` for the letter, `app.css` for the app pages), Google Fonts
- **No build step**, no JS framework, no npm.

## Quick start

```bash
python -m venv .venv
.venv\Scripts\activate          # Windows; use `source .venv/bin/activate` elsewhere
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser # optional: for /admin/
python manage.py runserver
```

Then open http://127.0.0.1:8000/. The landing page links to sign-up and to a sample letter at `/demo/`, and your letters live at `/dashboard/`. On Windows you can also double-click `run.bat` or run `run.ps1` once `.venv` exists.
