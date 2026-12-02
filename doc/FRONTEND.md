# Frontend

## Templates

| Template | Rendered by | Notes |
|---|---|---|
| `letter/index.html` | `index` | Full design. Config arrives via `json_script`. Includes local audio/video file pickers |
| `letter/public_letter.html` | `public_letter` | Same markup as `index.html`, with file pickers commented out. Config arrives via `json_script`. Shows a fixed "Draft preview" banner when `is_preview` |
| `letter/base_app.html` | — | Shared layout for the app pages: header with brand and login/logout, flash messages, minimal CSS |
| `letter/dashboard.html` | `dashboard` | Letter cards with share link, Edit, View/Preview, Publish/Unpublish, and Delete |
| `letter/create_letter.html` | `create_letter`, `edit_letter` | Letter form grouped by `LetterForm.FIELDSETS`, with a small script that relabels the date field per letter type (hidden for SORRY). Reasons formset (prefix `reasons`). On edit it adds a media list and an upload form submitted with `fetch` |
| `letter/register.html`, `registration/login.html` | `register_view`, `LoginView` | Auth forms |

Both letter pages use these Google Fonts: Cormorant Garamond, Great Vibes, Playfair Display, and Plus Jakarta Sans.

## The config contract: `window.DJANGO_LOVE_LETTER_CONFIG`

The server provides this object, and `script.js` reads it as `LOVE_LETTER_CONFIG`. If the object is missing, the script falls back to the hard-coded sample config at the top of the file.

```js
{
  letterType: "LOVE",                       // LOVE | ANNIVERSARY | BIRTHDAY | SORRY | OTHER (public letters only; legacy page omits it → LOVE)
  recipientName: "…", senderName: "…",
  anniversaryDate: "2023-02-14",            // "YYYY-MM-DD[THH:MM:SS]" parsed as local time; "" for none
  siteTitle: "…",                           // sets document.title
  heroHeadline: "…",                        // escaped; only bare <span>…</span> is kept as markup
  heroTagline: "…",                         // plain text (textContent)
  letter: { title, date, salutation, bodyParagraphs: ["…"], closing, signature },  // all escaped
  photos: [ { url, caption, date } ],
  music:  { title, artist, url },          // title/artist shown on the player; empty title → "Our Song"
  video:  { title, url },                  // title → video card heading; no url → card hidden on public letters
  reasonsWhyILoveYou: [ { icon, title, description } ],
  heartMilestones: { "1": "…", "5": "…" },  // from seed_data.HEART_MILESTONES
  currentHeartCount: 0,
  heartUrl: "/api/heart-click/"             // POST target for the heart button
}
```

Whenever you change a view's `config_dict`, keep it in sync with this shape.

**Escaping rule:** `script.js` defines `escapeHtml()` and `escapeHtmlAllowSpan()` at the top. Any config value written into `innerHTML` must go through one of them, or be set with `textContent` instead.

## `static/letter/js/script.js` sections

The file starts with `getCsrfToken()`, the escape helpers, and the fallback config. After that it is organised into numbered blocks:

1. Populate text content from config (hero, letter, footer, music labels)
2. Ambient background canvas (floating hearts and petals)
3. Scroll reveal (`IntersectionObserver` on `.reveal-section`)
4. Tap-to-open envelope and fold-back
5. Counter (from `anniversaryDate`, depends on `letterType`):
   - no date, or SORRY → the whole section is hidden
   - BIRTHDAY → countdown to the next birthday, "Turning N" (when the year is plausible), "N sleeps to go", and a "Happy Birthday!" state on the day itself
   - LOVE / ANNIVERSARY → time together, with sunrise and heartbeat pills (countdown if the date is in the future)
   - OTHER → "Since Our Special Day" (countdown if in the future)
6. Photo gallery and lightbox, with gradient placeholder cards when an image fails to load
7. Audio player: pill bar, seek, volume, local file loader, and a synthesised fallback melody
8. Video player: sets the card heading from `video.title`. On public letters with no video it hides the card and centres the audio card
9. "Reasons" 3D flip cards
10. Heart button: particle burst, POST to `heartUrl`, milestone toasts

Key element IDs (keep them stable): `ambientCanvas`, `musicPillBar`, `envelopeContainer`, `waxSeal`, `letterCardContainer`, `letterBodyContent`, `counterSection`, `counterTitle`, `counterSubtitle`, `daysCount`/`hoursCount`/`minutesCount`/`secondsCount`, `milestoneSunrises(Icon)`, `milestoneHeartbeats(Icon)`, `milestoneThird`, `videoCard`, `videoCardTitle`, `photoGalleryGrid`, `coreAudioPlayer`, `coreVideoPlayer`, `reasonsGrid`, `burstHeartBtn`, `heartClickCount`, `heartMilestoneMsg`, `toastNotice`, `lightboxModal`.

## `static/letter/css/style.css`

One stylesheet. Design tokens live in `:root` at the top. Sections follow the page order: base and canvas, music pill, hero, envelope (3D flap, pockets, wax seal, parchment), timer, polaroid gallery (washi tape, placeholder frames), lightbox, media suite (audio controls, seek bar, volume, file inputs, video), toast, reasons flip cards, heart burst, footer, and a `prefers-reduced-motion` block. Breakpoints sit at 520, 600, 640, and 800 px. There is no dark-mode variant.
