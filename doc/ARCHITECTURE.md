# Architecture

## Overview

One Django project (`love_project`) with one app (`letter`). The server renders HTML pages. The receiver's letter page embeds the letter's data as JSON, and `journey.js` builds the step-by-step journey from it in the browser. There is no SPA framework and no REST framework. The only background requests are the heart-tap POST and the media upload POST.

How it fits together:

- **Senders** register, then write letters in the editor (`/letters/new/`, `/letters/<pk>/edit/`). They upload photos, a song and a video, and publish from the dashboard.
- **Receivers** open `/love/<slug>/` and go through the journey. The slug is a random 32-hex-char ID.
- **Visitors** see a landing page at `/` and can try a sample journey at `/demo/`.

The UI came from a Lovable rebuild (React + Supabase) and was ported back into Django. Supabase, its auth and storage, and the React toolchain were **not** brought over. Auth, storage and data stay in Django.

## Data model

```
auth.User 1───* Letter 1───* LetterMedia          (media_type: PHOTO | AUDIO | VIDEO)
                       1───* LetterReason          (flip cards)
                       1───* LetterTimelineEvent   ("Our Story" step)
                       1───* LetterQuestion        (Q&A step)

Legacy, no longer used by any page:
LoveLetterConfig (singleton)   Photo   ReasonWhyILoveYou   HeartClickCount (singleton)
```

### `Letter`
| Field | Notes |
|---|---|
| `owner` | FK User, `related_name="letters"`, cascade |
| `slug` | `uuid4().hex`, unique, not editable. Used in `/love/<slug>/` |
| `letter_type` | LOVE, SORRY, BIRTHDAY, ANNIVERSARY, OTHER. Controls the date-field label, whether the love/forgive question appears, and how the final-screen counter behaves |
| `status` | DRAFT (default) or PUBLISHED |
| `sender_name`, `recipient_name` | required |
| `anniversary_date` | `DateField`, optional. "Special date": relationship start, anniversary, or birthday depending on type |
| `site_title` | browser tab title |
| `welcome_heading`, `welcome_intro` | first screen; heading defaults to "Hello, <recipient>" |
| `letter_title`, `letter_date`, `salutation`, `body_paragraphs`, `closing`, `signature` | the letter. Paragraphs are separated by a blank line (`get_paragraphs()`) |
| `heart_target` | taps needed in the heart challenge, 1–100 (validated), default 12 |
| `final_heading`, `final_message` | last screen; heading defaults to "You Are My Forever" |
| `music_title`, `music_artist` | labels for the music pill; the song file is the first AUDIO `LetterMedia` |
| `video_title` | shown in the editor as **Memories heading**: the title of the Memories card and collage (the column name is historical) |
| `hero_headline`, `hero_tagline` | from the old long-scroll page; **no longer shown or edited** (kept so no data is lost) |
| `template_key` | default `"classic"`, unused (reserved for themes) |
| `heart_count` | per-letter heart counter |
| `created_at`, `updated_at`, `published_at` | `published_at` is set the first time the letter is published |

Default ordering: `-created_at`.

### Related rows
- **`LetterMedia`**: `media_type`, `file` (stored at `letters/<letter_id>/<media_type>/<filename>`), `caption`, `date`, `order`, `uploaded_at`. The journey plays the first AUDIO as background music and shows every PHOTO and VIDEO in the Memories collage.
- **`LetterReason`**: `icon` (default ✨), `title`, `description` (optional), `order`.
- **`LetterTimelineEvent`**: `icon` (default 💞), `date_label` (free text such as "June 2023"), `title`, `description`, `order`.
- **`LetterQuestion`**: `question`, `options` (JSON list of strings), `is_quiz`, `correct_index` (index into `options`, quizzes only), `correct_feedback`, `wrong_feedback`, `order`.

All four are ordered by `order, id`. The editor rewrites reasons, timeline events and questions wholesale on each save (`LetterForm.save_lists`).

## Request lifecycle (receiver)

1. `GET /love/<slug>/` → `public_letter` looks up the letter by slug. It returns 404 unless the letter is PUBLISHED or the viewer is its owner, in which case it shows a draft preview with a banner.
2. `build_journey_config(letter)` gathers the letter, media, reasons, timeline and questions into one dict ([FRONTEND.md](FRONTEND.md) documents the shape). Published letters also get `heartUrl`.
3. `journey.html` outputs it with `{{ config_dict|json_script:"journey-config" }}`, and `journey.js` runs the steps.
4. Each tap in the heart challenge sends `POST /love/<slug>/heart/` with the CSRF token. The server increments `heart_count` atomically.

`/demo/` renders the same template with `seed_data.DEMO_LETTER` and no `heartUrl`.

## Request lifecycle (sender)

1. `GET /letters/new/` or `/letters/<pk>/edit/` renders `LetterForm` grouped by `FIELDSETS`. On edit it also shows the media manager.
2. `editor.js` turns the hidden `reasons_json`, `timeline_json` and `questions_json` inputs into editable lists and keeps the JSON updated.
3. On POST, `LetterForm` validates the model fields and the three JSON lists (`clean_*_json`), saves the letter, then `save_lists()` replaces the related rows.
4. Media uploads go separately to `/letters/<pk>/media/` with `fetch`.

## Authentication

Django's built-in auth with username and password (Lovable's email login, Google sign-in and password reset were not ported). Settings: `LOGIN_URL = "letter:login"`, `LOGIN_REDIRECT_URL = "letter:dashboard"`, `LOGOUT_REDIRECT_URL = "letter:login"`. `RegisterForm` adds a required, case-insensitively unique email. Logout is a POST from the header. Owner checks use `get_object_or_404(Letter, pk=pk, owner=request.user)`.

## Media upload rules (`upload_letter_media`)

| Type | Extensions | Max size |
|---|---|---|
| PHOTO | .jpg .jpeg .png .webp | 10 MB |
| AUDIO | .mp3 .wav .m4a .ogg | 20 MB |
| VIDEO | .mp4 .webm .mov | 100 MB |

The view checks only the file extension and size, not the actual content.
