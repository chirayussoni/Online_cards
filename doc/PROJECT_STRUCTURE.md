# Project Structure

```
Online_cards/
├── manage.py                         # Django CLI entry point (settings: love_project.settings)
├── requirements.txt                  # django>=6.0
├── run.bat                           # Windows launcher: uses .venv if present; check, migrate, runserver on 127.0.0.1:8000
├── run.ps1                           # PowerShell version of run.bat
├── README.md                         # Short quick start; points to doc/
├── .gitignore                        # pycache, sqlite, .env, .venv, media, staticfiles, IDE dirs
├── .venv/                            # Local virtualenv (ignored)
├── db.sqlite3                        # Development database (committed)
├── db_backup_before_phase1.sqlite3   # DB snapshot taken before the multi-user "phase 1" migration
│
├── doc/                              # Project documentation (this folder)
│
├── love_project/                     # Django project package
│   ├── settings.py                   # Settings: env-driven SECRET_KEY/DEBUG/ALLOWED_HOSTS, SQLite, static/media, auth redirects
│   ├── urls.py                       # Root router: /admin/ + include('letter.urls'); serves media/static when DEBUG
│   ├── wsgi.py / asgi.py             # Server entry points
│   └── __init__.py
│
└── letter/                           # The only app
    ├── models.py                     # Legacy singleton models + multi-user Letter/LetterMedia/LetterReason
    ├── views.py                      # Legacy index + heart API; register, dashboard, create/edit, publish, delete, media, public letter, heart
    ├── urls.py                       # All app routes (namespace "letter"), see API_REFERENCE.md
    ├── forms.py                      # RegisterForm, LetterForm, MediaUploadForm, LetterReasonFormSet
    ├── seed_data.py                  # Default photos/reasons, HEART_MILESTONES, ensure_seed_data(), get_milestone_message()
    ├── admin.py                      # Admin for legacy models + Letter (with inlines), LetterMedia, LetterReason
    ├── apps.py                       # LetterConfig
    ├── tests.py                      # 21 tests: legacy page, auth, letter CRUD/ownership, publish, public/preview, hearts, uploads
    ├── management/commands/
    │   └── seed_letter.py            # `manage.py seed_letter [--reset]`: seeds legacy sample data
    ├── migrations/
    │   ├── 0001_initial.py           # Legacy models (LoveLetterConfig, Photo, ReasonWhyILoveYou, HeartClickCount)
    │   ├── 0002_letter_lettermedia.py# Multi-user Letter + LetterMedia
    │   └── 0003_letterreason.py      # LetterReason
    ├── templates/
    │   ├── letter/
    │   │   ├── index.html            # Legacy single-letter page (full design)
    │   │   ├── public_letter.html    # Public letter page (copy of index.html, upload UI commented out; draft-preview banner)
    │   │   ├── base_app.html         # Shared layout for app pages (header, login/logout, messages, minimal CSS)
    │   │   ├── dashboard.html        # "My Letters": share link, edit, preview, publish, delete
    │   │   ├── create_letter.html    # Create/edit: letter form, reasons formset, media upload/list
    │   │   └── register.html         # Sign-up form
    │   └── registration/
    │       └── login.html            # Login form for Django's auth LoginView
    └── static/letter/
        ├── css/style.css             # Whole design system (~1550 lines)
        └── js/script.js              # All client behaviour (~1000 lines)
```

## Not in the repo, but expected at runtime

| Path | Purpose |
|---|---|
| `media/` | Uploaded files (`MEDIA_ROOT`). Created on first upload. Legacy uploads go to `audio/`, `video/`, `photos/`; multi-user uploads go to `letters/<letter_id>/<PHOTO|AUDIO|VIDEO>/` |
| `staticfiles/` | Output of `collectstatic` (`STATIC_ROOT`) |
| `templates/` | Project-level template dir listed in `TEMPLATES.DIRS`; doesn't exist yet |

## Tracked files to decide on

`db.sqlite3` and `db_backup_before_phase1.sqlite3` are still tracked even though `.gitignore` matches them. See [KNOWN_ISSUES.md](KNOWN_ISSUES.md).
