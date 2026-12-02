# Architecture

## Overview

One Django project (`love_project`) with one app (`letter`). The server renders a single HTML page per letter and embeds the letter's data as JSON. `script.js` reads that JSON and builds the interactive parts (gallery, flip cards, counter, audio, hearts). There is no SPA and no REST framework. The only XHR calls are the heart-click POST and the media upload POST.

Two systems live side by side.

### 1. Legacy single-letter system

- One site-wide letter, edited in Django Admin.
- Models: `LoveLetterConfig` (singleton, `id=1`), `Photo`, `ReasonWhyILoveYou`, `HeartClickCount` (singleton).
- View: `index` at `/`. It calls `ensure_seed_data()` (in `letter/seed_data.py`), which creates default photos and reasons on first visit.
- Heart API: `api_heart_click` at `/api/heart-click/` (GET returns the count; POST increments it).
- Template: `letter/index.html`.

### 2. Multi-user letter platform

- Users register and log in, then create letters on a dashboard. Each letter has a random 32-hex-char `slug` for its public URL.
- Models: `Letter` (FK to `User`), `LetterMedia` (photo, audio, or video files for a letter), `LetterReason` (flip cards for a letter).
- Views: `register_view`, `dashboard`, `create_letter`, `edit_letter` (letter form plus `LetterReasonFormSet` plus media list and upload), `toggle_publish`, `delete_letter`, `upload_letter_media`, `delete_letter_media`, `public_letter`, `heart_click`. Routes are listed in [API_REFERENCE.md](API_REFERENCE.md).
- Lifecycle: new letters are saved as `DRAFT`, and you land in the editor. Publish/Unpublish on the dashboard toggles `status` and sets `published_at` the first time. Only `PUBLISHED` letters are public. The owner can preview a draft at its public URL, and the page shows a "Draft preview" banner.
- Templates: `letter/public_letter.html` (the letter design) and app pages that extend `letter/base_app.html`.

`db_backup_before_phase1.sqlite3` is the snapshot taken before this phase began.

## Data model

```
auth.User 1───* Letter 1───* LetterMedia   (media_type: PHOTO | AUDIO | VIDEO)
                       1───* LetterReason

Legacy (no relations):
LoveLetterConfig (singleton)   Photo   ReasonWhyILoveYou   HeartClickCount (singleton)
```

### `Letter`
| Field | Notes |
|---|---|
| `owner` | FK User, `related_name="letters"`, cascade |
| `slug` | `uuid4().hex`, unique, not editable. Used in `/love/<slug>/` |
| `letter_type` | LOVE, SORRY, BIRTHDAY, ANNIVERSARY, OTHER. Sent to the page as `letterType`; currently changes the date field on the form and the counter section only (see FRONTEND.md). The rest of the page is still love-themed for every type |
| `status` | DRAFT (default) or PUBLISHED |
| `sender_name`, `recipient_name` | required |
| `anniversary_date` | `DateField`, optional. Labelled "Special date" in the form. It is the relationship start date, anniversary, or birthday, depending on `letter_type` |
| `site_title`, `hero_headline`, `hero_tagline` | hero section |
| `letter_title`, `letter_date`, `salutation`, `body_paragraphs`, `closing`, `signature` | letter body. Paragraphs are separated by a blank line (`get_paragraphs()`) |
| `music_title`, `music_artist`, `video_title` | text shown on the music player and as the video card heading; the files themselves are `LetterMedia` rows |
| `template_key` | default `"classic"`, **not used anywhere yet** (reserved for future themes) |
| `heart_count` | per-letter heart counter |
| `created_at`, `updated_at`, `published_at` | `published_at` is set the first time the letter is published |

Default ordering: `-created_at`.

### `LetterMedia`
`letter` FK (`related_name="media"`), `media_type`, `file` (stored at `letters/<letter_id>/<media_type>/<filename>`), `caption`, `date`, `order`, `uploaded_at`. Ordered by `order, id`. `public_letter` uses every PHOTO, the first AUDIO, and the first VIDEO.

### `LetterReason`
`letter` FK (`related_name="reasons"`), `icon` (emoji, default ✨), `title`, `description`, `order`.

### Legacy models
`LoveLetterConfig` mirrors the `Letter` text fields and adds `music_file`/`music_url` and `video_file`/`video_url`. `get_music_src()` and `get_video_src()` prefer the uploaded file over the URL. `Photo` has `image_file` or `image_url`. Seeded photos point to `photos/memory1.jpg`…`memory6.jpg`, which don't exist, so the frontend shows its gradient placeholder cards instead.

## Request lifecycle (public letter)

1. `GET /love/<slug>/` → `public_letter` looks up the letter by slug. It returns 404 unless the letter is PUBLISHED or the viewer is its owner (draft preview).
2. The view builds `config_dict` (see [FRONTEND.md](FRONTEND.md) for its shape) from the letter, its media, and its reasons.
3. The template outputs the dict with `{{ config_dict|json_script:"love-letter-config" }}`. An inline script assigns it to `window.DJANGO_LOVE_LETTER_CONFIG`.
4. `script.js` merges in fallback defaults and renders each section.
5. A click on the heart button sends `POST config.heartUrl` (`/love/<slug>/heart/`) with the `X-CSRFToken` header. The server increments the count atomically and returns `{count, milestone}`.

The legacy `index` view follows the same steps using its singleton models, with `heartUrl` pointing to `/api/heart-click/`.

## Authentication

Django's built-in auth. Settings: `LOGIN_URL = "letter:login"`, `LOGIN_REDIRECT_URL = "letter:dashboard"`, `LOGOUT_REDIRECT_URL = "letter:login"`. `RegisterForm` extends `UserCreationForm` with a required, case-insensitively unique email. The login template is `registration/login.html`, so Django's `LoginView` can use it without extra configuration. Login is at `/login/`, and logout is a POST to `/logout/` (the header has a button for it). Owner checks happen in the views through `get_object_or_404(Letter, pk=pk, owner=request.user)`.

## Media upload rules (`upload_letter_media`)

| Type | Extensions | Max size |
|---|---|---|
| PHOTO | .jpg .jpeg .png .webp | 10 MB |
| AUDIO | .mp3 .wav .m4a .ogg | 20 MB |
| VIDEO | .mp4 .webm .mov | 100 MB |

The view checks only the file extension, not the actual content type.
