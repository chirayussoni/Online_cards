# Online Cards — Digital Love Letter

A Django web app for writing animated, personal "digital letters": a 3D envelope that opens to reveal a letter, a days-together counter, a polaroid photo gallery, a music and video player, flip cards with "reasons why", and a heart button that counts clicks.

The project is partway through a migration. It began as a **single-letter site** configured through Django Admin. It is becoming a **multi-user platform** where anyone can register, write letters of several types (love, sorry, birthday, anniversary, other), and share each one through a private public link (`/love/<slug>/`).

> **Current state (2026-12-02):** the app works end to end. You can register, write a letter with reasons, upload photos, music, and video, publish it, share the link, and receive hearts. 21 tests pass. The items still open are in [KNOWN_ISSUES.md](KNOWN_ISSUES.md).

## Documentation index

| Doc | What it covers |
|---|---|
| [PROJECT_STRUCTURE.md](PROJECT_STRUCTURE.md) | Every file and folder and what it does |
| [ARCHITECTURE.md](ARCHITECTURE.md) | How the pieces fit: legacy vs. multi-user flows, data models, request lifecycle |
| [API_REFERENCE.md](API_REFERENCE.md) | URL routes and JSON endpoints, both wired and intended |
| [FRONTEND.md](FRONTEND.md) | Templates, the `DJANGO_LOVE_LETTER_CONFIG` contract, JS modules, CSS |
| [DEVELOPMENT.md](DEVELOPMENT.md) | Setup, running, migrations, seeding, testing |
| [AGENTS.md](AGENTS.md) | Rules and context for AI coding agents working in this repo |
| [KNOWN_ISSUES.md](KNOWN_ISSUES.md) | Bugs, gaps, and security concerns, with fixes |
| [CHANGELOG.md](CHANGELOG.md) | History of changes, including documentation updates |

## Tech stack

- **Backend:** Python 3.13, Django 6.1 (`requirements.txt` pins `django>=6.0`)
- **Database:** SQLite (`db.sqlite3`)
- **Frontend:** Django templates, vanilla JavaScript (one file), hand-written CSS (one file), Google Fonts
- **No build step**, no JS framework, no npm.

## Quick start

```bash
python -m venv .venv
.venv\Scripts\activate          # Windows; use `source .venv/bin/activate` elsewhere
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_letter     # optional: sample data for the legacy page
python manage.py runserver
```

Then open http://127.0.0.1:8000/register/ to create an account. Your letters live at `/dashboard/`. Windows users can also double-click `run.bat` or run `run.ps1` after creating `.venv`.
