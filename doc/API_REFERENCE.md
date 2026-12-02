# Routes & API Reference

All app routes live in the `letter` namespace (`app_name = "letter"`). Reverse them as `letter:<name>`. They are defined in `letter/urls.py`.

## Pages and actions

| Path | Name | View | Method | Auth |
|---|---|---|---|---|
| `/` | `index` | `index` | GET | public (legacy single-letter page) |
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
| `/api/heart-click/` | `api_heart_click` | `api_heart_click` | GET/POST (JSON) | public (legacy) |
| `/admin/` | — | Django admin | — | staff |

"Owner" means the view looks up `Letter(pk=pk, owner=request.user)` and returns 404 for anyone else. After creating a letter you are sent to its edit page. Publishing, deleting, and editing redirect to the dashboard or the editor with a flash message.

## JSON endpoints

All POST endpoints are CSRF protected. The letter page's JS sends `X-CSRFToken`, read from `<meta name="csrf-token">` or the `csrftoken` cookie.

### `POST /love/<slug>/heart/`
Atomically increments `Letter.heart_count`. Returns 404 for drafts and 405 for GET.
```json
{"status": "ok", "count": 12, "milestone": ""}
```
`milestone` comes from `seed_data.get_milestone_message()`: fixed text at 1, 5, 10, 25, 50, and 100, and a generic message at any other multiple of 10.

### `GET|POST /api/heart-click/` (legacy, global counter)
Same response shape. POST increments `HeartClickCount`; GET only reads it.

### `POST /letters/<pk>/media/`
Multipart form fields: `media_type` (PHOTO|AUDIO|VIDEO), `file`, `order`, and optionally `caption` and `date`. The editor page submits it with `fetch` and reloads when it succeeds.
- 200: `{"status": "success", "media_id": 3, "url": "/media/letters/1/PHOTO/a.jpg", "media_type": "PHOTO"}`
- 400: `{"error": {...form errors...}}`, `{"error": "Unsupported file extension."}`, or `{"error": "File size exceeds the allowed limit."}`
- 404 if you don't own the letter. 405 for anything other than POST.
