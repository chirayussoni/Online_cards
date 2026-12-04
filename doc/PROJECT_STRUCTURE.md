# Project Structure

```
Online_cards/
├── manage.py                         # Django CLI entry point (settings: love_project.settings)
├── requirements.txt                  # Django, dj-database-url, psycopg, gunicorn, whitenoise, django-storages[s3]
├── build.sh                          # Render build: install, collectstatic, migrate, optional superuser
├── .python-version                   # Python version for Render (3.13)
├── run.bat                           # Windows launcher: uses .venv if present; check, migrate, runserver on 127.0.0.1:8000
├── run.ps1                           # PowerShell version of run.bat
├── README.md                         # Short quick start; points to doc/
├── .gitignore                        # pycache, sqlite, .env, .venv, media, staticfiles, IDE dirs, lovable-ui.zip
├── .venv/                            # Local virtualenv (ignored)
├── db.sqlite3                        # Local development database (ignored, not committed)
├── lovable-ui.zip                    # The Lovable export the UI was ported from (ignored, reference only)
│
├── doc/                              # Project documentation (this folder)
│
├── love_project/                     # Django project package
│   ├── settings.py                   # Env-driven settings: DATABASE_URL (Neon) or SQLite, WhiteNoise, S3 bucket or local media, HTTPS cookies when DEBUG is off
│   ├── urls.py                       # Root router: /admin/ + include('letter.urls'); serves /media/ itself when no bucket is configured
│   ├── wsgi.py / asgi.py             # Server entry points
│   └── __init__.py
│
└── letter/                           # The only app
    ├── models.py                     # Letter, LetterMedia, LetterReason, LetterTimelineEvent, LetterQuestion (+ unused legacy singletons)
    ├── views.py                      # Landing, demo, public letter (journey), heart, register, dashboard, editor, publish, delete, media
    ├── urls.py                       # All app routes (namespace "letter"), see API_REFERENCE.md
    ├── forms.py                      # RegisterForm, LetterForm (incl. JSON list fields + save_lists), MediaUploadForm
    ├── seed_data.py                  # DEMO_LETTER for /demo/, heart milestones, legacy seed data and ensure_seed_data()
    ├── admin.py                      # Admin: Letter with reason/timeline/question/media inlines; legacy models
    ├── apps.py                       # LetterConfig
    ├── tests.py                      # 26 tests: landing/demo, auth, editor + lists, ownership, publish, journey config, hearts, uploads
    ├── management/commands/
    │   └── seed_letter.py            # `manage.py seed_letter [--reset]`: seeds the legacy singleton models
    ├── migrations/
    │   ├── 0001_initial.py           # Legacy models (LoveLetterConfig, Photo, ReasonWhyILoveYou, HeartClickCount)
    │   ├── 0002_letter_lettermedia.py# Letter + LetterMedia
    │   ├── 0003_letterreason.py      # LetterReason
    │   └── 0004_journey_content.py   # Journey fields on Letter, LetterTimelineEvent, LetterQuestion
    ├── templates/
    │   ├── letter/
    │   │   ├── base_app.html         # Layout for app pages: header (My letters / Log out / Sign in), toasts, app.css
    │   │   ├── _field.html           # One form field: label, input, help text, errors
    │   │   ├── landing.html          # Home page: hero, "Write a letter" / "See an example", feature cards
    │   │   ├── journey.html          # The letter page for the receiver (and /demo/); loads journey.js
    │   │   ├── dashboard.html        # "My Letters": share link + Copy, Edit, View/Preview, Publish, Delete (confirm dialog)
    │   │   ├── create_letter.html    # Editor: media manager (edit only), letter sections, reasons/timeline/questions lists
    │   │   └── register.html         # Sign-up form
    │   └── registration/
    │       └── login.html            # Sign-in form for Django's LoginView
    └── static/letter/
        ├── css/style.css             # Letter design system: tokens, envelope, wax seal, burst particles (~1550 lines)
        ├── css/journey.css           # Journey steps, counter, captions (ported from Lovable)
        ├── css/app.css               # App pages (Lovable's shadcn look in plain CSS)
        ├── js/journey.js             # The 8-step receiver journey
        └── js/editor.js              # Editor: list editing, date-field label per type, media upload
```

## Not in the repo, but expected at runtime

| Path | Purpose |
|---|---|
| `media/` | Uploaded files (`MEDIA_ROOT`). Letter uploads go to `letters/<letter_id>/<PHOTO|AUDIO|VIDEO>/` |
| `staticfiles/` | Output of `collectstatic` (`STATIC_ROOT`) |
| `templates/` | Project-level template dir listed in `TEMPLATES.DIRS`; doesn't exist yet |
