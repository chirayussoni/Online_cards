# Routes & API Reference

All app routes live in the `letter` namespace (`app_name = "letter"`). Reverse them as `letter:<name>`. They are defined in `letter/urls.py`.

## Pages and actions

| Path | Name | View | Method | Auth |
|---|---|---|---|---|
| `/` | `index` | `index` | GET | public (landing page) |
| `/demo/` | `demo` | `demo` | GET | public (sample journey; hearts counted only in the browser) |
| `/register/` | `register` | `register_view` | GET/POST | logged-out (redirects to dashboard if logged in) |
| `/login/` | `login` | `auth.LoginView` (`registration/login.html`) | GET/POST | — |
| `/logout/` | `logout` | `auth.LogoutView` | **POST only** | — |
| `/dashboard/` | `dashboard` | `dashboard` | GET | login |
| `/letters/new/` | `create_letter` | `create_letter` | GET/POST | login |
| `/letters/<pk>/edit/` | `edit_letter` | `edit_letter` | GET/POST | owner |
| `/letters/<pk>/publish/` | `toggle_publish` | `toggle_publish` | POST | owner |
| `/letters/<pk>/delete/` | `delete_letter` | `delete_letter` | POST | owner (also deletes files) |
| `/letters/<pk>/media/` | `upload_letter_media` | `upload_letter_media` | POST (JSON) | owner |
| `/letters/<pk>/media/<media_id>/delete/` | `delete_letter_media` | `delete_letter_media` | POST | owner |
| `/love/<slug>/` | `public_letter` | `public_letter` | GET | public if PUBLISHED; owner can preview drafts |
| `/love/<slug>/heart/` | `heart_click` | `heart_click` | POST (JSON) | public, PUBLISHED only |
| `/admin/` | — | Django admin | — | staff |

"Owner" means the view looks up `Letter(pk=pk, owner=request.user)` and returns 404 for anyone else. Creating a letter sends you to its edit page. Publishing and deleting redirect to the dashboard, and saving redirects back to the editor, each with a toast message.

The old global counter `/api/heart-click/` was removed with the legacy single-letter page.

## Editor form (`create_letter`, `edit_letter`)

Ordinary form fields for the `Letter` model (see `LetterForm.Meta.fields`), plus three hidden fields that `editor.js` fills with JSON:

| Field | JSON shape | Server rules |
|---|---|---|
| `reasons_json` | `[{icon, title, description}]` | rows without a title are dropped; empty icon → ✨ |
| `timeline_json` | `[{icon, date_label, title, description}]` | rows without a title are dropped; empty icon → 💞 |
| `questions_json` | `[{question, options: [str], is_quiz, correct_index, correct_feedback, wrong_feedback}]` | blank options are dropped (max 8); questions with no text or no options are dropped; `correct_index` is kept only for quizzes when it's in range; `wrong_feedback` is cleared for non-quizzes |

Each list is capped at 50 items. Invalid JSON re-renders the form with an error. On save, `LetterForm.save_lists()` replaces the letter's existing rows with the submitted lists, in order.

## JSON endpoints

All POST endpoints are CSRF protected. `journey.js` and `editor.js` send the `csrftoken` cookie value (`X-CSRFToken` header or the form's token).

### `POST /love/<slug>/heart/`
Atomically increments `Letter.heart_count`. Returns 404 for drafts and 405 for GET. `journey.js` calls it once per tap in the heart-challenge step. Draft previews and `/demo/` have no `heartUrl`, so their taps aren't sent.
```json
{"status": "ok", "count": 12, "milestone": ""}
```
`milestone` comes from `seed_data.get_milestone_message()`: fixed text at 1, 5, 10, 25, 50, and 100, and a generic message at any other multiple of 10.

### `POST /letters/<pk>/media/`
Multipart form fields: `media_type` (PHOTO|AUDIO|VIDEO, defaults to PHOTO in the form), `file`, `order`, and optionally `caption` and `date`. The editor submits it with `fetch` and reloads when it succeeds.
- 200: `{"status": "success", "media_id": 3, "url": "/media/letters/1/PHOTO/a.jpg", "media_type": "PHOTO"}`
- 400: `{"error": {...form errors...}}`, `{"error": "Unsupported file extension."}`, or `{"error": "File size exceeds the allowed limit."}`
- 404 if you don't own the letter. 405 for anything other than POST.
