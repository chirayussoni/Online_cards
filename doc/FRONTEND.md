# Frontend

There are two kinds of page, each with its own CSS:

| Kind | Templates | CSS | JavaScript |
|---|---|---|---|
| **The letter** (what the receiver sees) | `journey.html` | `style.css` + `journey.css` | `journey.js` |
| **App pages** (landing, auth, dashboard, editor) | everything extending `base_app.html` | `app.css` | `editor.js` (editor only), small inline scripts |

The UI was designed in Lovable (React + Tailwind/shadcn) and ported to plain templates, CSS and JavaScript. No build step is needed.

## Templates

| Template | Rendered by | Notes |
|---|---|---|
| `letter/journey.html` | `public_letter`, `demo` | Canvas, `<main id="journey">`, draft-preview banner when `is_preview`, config via `json_script` (`#journey-config`) |
| `letter/base_app.html` | — | Header (brand, My letters, Log out / Sign in), messages shown as toasts, inline 💌 favicon |
| `letter/_field.html` | — | One form field: `div.field#field-<name>`, label, input, `p.helptext#help-<name>`, errors |
| `letter/landing.html` | `index` | Hero + feature cards (`LANDING_FEATURES` in `views.py`) |
| `letter/dashboard.html` | `dashboard` | Letter cards: share link + Copy, Edit, View/Preview, Publish/Unpublish, Delete with a `<dialog>` confirmation |
| `letter/create_letter.html` | `create_letter`, `edit_letter` | Media manager (edit only), letter sections from `LetterForm.FIELDSETS`, three list editors (`[data-list]`) |
| `letter/register.html`, `registration/login.html` | `register_view`, `LoginView` | Card-style auth forms (username + password) |

## The journey config (`#journey-config`)

`build_journey_config()` in `views.py` produces this (and `seed_data.DEMO_LETTER` has the same shape):

```js
{
  letterType: "LOVE",              // LOVE | ANNIVERSARY | BIRTHDAY | SORRY | OTHER
  recipientName: "…", senderName: "…",
  anniversaryDate: "2023-02-14",   // "YYYY-MM-DD", parsed as local time; "" for none
  siteTitle: "…",                  // used for <title> by the template
  letter: { title, date, salutation, bodyParagraphs: ["…"], closing, signature },
  memories: [ { type: "photo" | "video", url, caption, date } ],  // every photo and video, upload order
  memoriesTitle: "…",              // Memories card heading (Letter.video_title); "" → "Our Memories"
  music:  { title, artist, url },  // no url → no music pill
  reasons:  [ { icon, title, description } ],
  timeline: [ { icon, dateLabel, title, description } ],
  questions: [ { question, options: ["…"], isQuiz, correctIndex, correctFeedback, wrongFeedback } ],
  welcomeHeading: "…", welcomeIntro: "…",
  heartTarget: 12,                 // 1–100
  finalHeading: "…", finalMessage: "…",
  heartUrl: "/love/<slug>/heart/"  // only on published letters
}
```

Whenever you change `build_journey_config`, keep `DEMO_LETTER` and `journey.js` in sync with it.

**Escaping rule:** `journey.js` builds every element with its `h()` helper, which inserts strings as text nodes, never as HTML. Don't use `innerHTML` with letter data.

## `static/letter/js/journey.js`

The file is one self-contained IIFE:

- **Helpers:** `h()` element builder (supports `--css-vars` in `style`), `later()` / `every()` timers that are cleared when the step changes, `typewriter()`, ambient canvas, `burst()` / `burstAt()` heart particles. Animations are skipped when `prefers-reduced-motion` is set.
- **Music:** if `music.url` is set, an `<audio>` element and a floating play/pause pill (hidden on the welcome step). "Let's Go" starts playback.
- **Steps**, in order (a step is skipped if it has nothing to show):

| Step | Shown when | Behaviour |
|---|---|---|
| `welcome` | always | Typed heading (`welcomeHeading` or "Hello, <name>"), intro, "From <sender>", Let's Go |
| `love` | LOVE, ANNIVERSARY ("Do you love me?"); SORRY ("Do you forgive me?") | The No button jumps away from the pointer or touch, YES grows 15% per try (max 2.2×), teasing lines |
| `letter` | always | Envelope opens, then the letter types out; "Show the whole letter" skips |
| `reasons` | there are reasons | Flip cards; at least `min(5, count)` must be revealed; grid centres up to 4 columns |
| `hearts` | always | Tap `heartTarget` times; each tap POSTs to `heartUrl` if present |
| `story` | there are timeline events | Dots + Previous/Next |
| `questions` | there are questions with options | Quiz questions mark right/wrong; others just acknowledge |
| `memories` | there are photos or videos | A card ("Open our memories"). On tap it floats away and the collage appears and fills the screen: once every photo and video has reported its real shape (`aspectOf`), `layoutCollage` tries every row count and keeps the arrangement whose total height best matches the space left on screen. Each tile has a random size weight (0.7–1.3), so no two are the same size. Rows fill the full width, very tall rows are shrunk, and tiles are never squeezed below a minimum size (phones scroll instead). It re-lays out on resize. Each tile also gets a random tilt and offset and drops in one after another. There are no play buttons: videos play by themselves, muted and looping, whenever any part is on screen (`IntersectionObserver`). Tapping a tile zooms it in place to fill most of the screen over a dimmed backdrop; a zoomed video gets its sound and the song pauses. Tapping anywhere else (or Esc, or resizing) zooms it back out, re-mutes it, and resumes the song |
| `final` | always | Heading, message, **live counter** (see below), signature, "Start again" |

- **Counter on the final screen** (from `anniversaryDate`): hidden with no date or for SORRY. BIRTHDAY counts down to the next birthday ("Turning N", "N sleeps to go", "Happy Birthday!" on the day). LOVE and ANNIVERSARY count time together (or count down if the date is in the future). OTHER counts "Since our special day".

**Responsive:** every step is checked at 390 px (phone), 820 px (tablet) and 1366 px (laptop) for sideways scrolling. The No button starts inside the card on narrow screens, the reasons grid centres up to 4 columns, and the collage column count adapts.

## `static/letter/js/editor.js`

- Relabels `#field-anniversary_date` for the selected letter type and hides it for SORRY.
- `listEditor()` renders each `[data-list]` container from its hidden JSON input and writes the JSON back on every change. Rows have ↑ / ↓ / Remove. The questions editor has a quiz checkbox, one radio per answer for the right answer, + Add answer, and feedback fields. New letters start with one empty reason.
- Media upload: sets the file picker's `accept` for the chosen type, posts with `fetch`, reloads on success, and shows errors inline.

## CSS

- **`style.css`**: the letter design system. Tokens in `:root` (`--rose-*`, `--parchment`, fonts, shadows, radii), plus the envelope, wax seal, letter preview and `.burst-particle` styles that the journey reuses. It also still contains styles for the old long-scroll sections (gallery, timer, media suite), which nothing uses now.
- **`journey.css`**: Lovable's journey styles (`.jr-*`), small replacements for the Tailwind utilities Lovable used, the counter (`.jr-counter`, `.jr-tiles`), the Memories card, collage (`.jr-collage`, `.jr-row`, `.jr-polaroid`, `--tilt`/`--shift`; widths are set by `layoutCollage`) and zoom (`.is-zoomed`, `.jr-zoom-backdrop`), and the preview banner. `[hidden]` is forced to `display: none`.
- **`app.css`**: Lovable's shadcn look in plain CSS. oklch colour tokens, `.btn` variants (`-outline`, `-ghost`, `-sm`, `-lg`, `-pill`, `-danger`, `-danger-text`), `.card`, `.field` inputs, toasts, landing, dashboard, editor rows, and `dialog.confirm`. `[hidden]` is forced to `display: none`.
