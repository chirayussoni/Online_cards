# Known Issues

Last reviewed: 2026-12-04. Ordered by impact.

## 🟠 Open: needs a decision from the owner

1. **The admin password is exposed in git history.** The old README and run scripts printed it, and it is still in past commits. Change it with `python manage.py changepassword admin`.
2. **Old database copies are still in git history.** They were untracked in `f798233`, but earlier commits of this public repo still contain them. Removing them completely means rewriting history, which is the owner's call.
3. **Legacy leftovers.** `LoveLetterConfig`, `Photo`, `ReasonWhyILoveYou`, `HeartClickCount`, `seed_letter`, the `hero_headline`/`hero_tagline` fields and the long-scroll sections of `style.css` are no longer used by any page. Removing them needs a migration that drops tables and columns, so it's left for a decision.
4. **Letter types only change the question step and the counter.** Birthday, Sorry, and Other letters still use love wording elsewhere in the journey: "Why I Love You", "Send Me Some Love!", the "You Are My Forever" default heading, "Made with love". Per-type wording or themes need a design decision. `template_key` is reserved for this.
5. **Deployment needs an upload bucket.** The code is ready for Render + Neon (see DEVELOPMENT.md), but uploads only persist once an S3-compatible bucket is configured. Without one, Render's free plan wipes uploaded photos, songs and videos on every restart.

## 🟡 Open: smaller gaps

6. **Upload validation checks only the extension and size.** Verifying the real content (for example with Pillow for images) would add a dependency. There is also no limit on how many files one letter can have.
7. **No rate limit on heart clicks.** Anyone can inflate a letter's count.
8. **Reordering media** works only by editing the `order` number (reasons, timeline and questions have ↑/↓), and that order decides the collage order. Timeline events can't have photos yet, the same gap as in Lovable's build. The `/demo/` letter has no sample photos, so its Memories step is skipped.
9. **Not ported from Lovable:** email login, Google/Lovable sign-in and password-reset emails (Django keeps username login; a reset flow needs an email backend).
10. Some files begin with a UTF-8 BOM (`models.py`, `admin.py`, `seed_letter.py`). It does no harm.

## ✅ Resolved

### 2026-12-04 (Memories step and responsiveness)
- **Only the first video was ever shown, and photos sat in a small strip on the final card.** All photos and videos now appear in a Memories collage before the final card, and the sender can upload several videos.
- **Responsiveness wasn't checked step by step.** Every step and app page is now checked on phone, tablet and laptop for sideways scrolling.
- **The editor showed raw storage paths (`2/AUDIO/song.mp3`) for uncaptioned files.** It shows the file name only.

### 2026-12-04 (Lovable UI merge, `ui-upgrade` branch)
- **The receiver experience was one long scrolling page.** It is now Lovable's 8-step journey, with our type-aware counter, photo captions and video heading kept on the final screen.
- **The app pages had a bare minimum style.** The landing page, sign-in, register, dashboard and editor now use Lovable's look (`app.css`).
- **The sender had no way to add a story, a quiz or a custom welcome/finale.** New timeline and question models plus journey fields, all editable in the editor.
- **Reasons could only be reordered by number.** The editor has ↑/↓/Remove for reasons, timeline events, questions and answers.
- **Dashboard share links had to be selected by hand, and delete used a browser `confirm()`.** There's now a Copy button and a proper confirmation dialog.
- **The media type defaulted to a blank "Select an option".** It defaults to Photo now.
- **`/favicon.ico` 404s.** There's an inline 💌 icon.


### 2026-12-02 (round 2)
- **The date field ignored the letter type.** It always said "Anniversary date", and the letter always showed a "days together" counter, which read `NaN` when no date was given. The form now relabels the field per type (hidden for Sorry). The letter page shows a birthday countdown for Birthday, time together for Love/Anniversary, "since" for Other, and hides the counter for Sorry or when there's no date.
- **`video_title` was unused, and the empty video card showed developer instructions to the recipient.** The video title is now the card heading, and the card is hidden when no video is uploaded. An empty song title falls back to "Our Song".
- **The create/edit form was one long unexplained list.** It is now grouped into sections with plain-English labels and help text explaining what each field does.

### 2026-12-02 (round 1)

- **The site wouldn't start.** `urls.py` referenced the missing `views.heart_click` and `views.api_upload_media`. The URLconf has been rewritten, and every view now has a route.
- **Multi-user views weren't routed** (register, login, logout, dashboard, create, edit, upload, public letter). All are routed now; see [API_REFERENCE.md](API_REFERENCE.md).
- **`public_letter.html` and `index.html` never ran their JavaScript.** An HTML comment opened with `<!--` and closed with `*/`, so the config and scripts were commented out. `public_letter.html` also loaded `script.js` twice. Both are fixed.
- **No publish flow.** Added a Publish/Unpublish button (`toggle_publish`), which sets `published_at` on first publish. Owners can preview their own drafts at the public URL, with a "Draft preview" banner.
- **No per-letter heart endpoint.** Added `heart_click`: POST only, published letters only, atomic `F()` increment.
- **No UI for reasons or media.** The editor now has a reasons formset and a media upload/remove section. Letters can also be deleted.
- **Multi-user models weren't in admin.** `Letter` (with inlines), `LetterMedia`, and `LetterReason` are now registered.
- **No logout.** Logout is now a POST form in the header.
- **`heartMilestones` was missing from the public config.** It is included now.
- **No tests.** There are now 19 tests in `letter/tests.py`.
- **Unstyled or partial HTML pages.** All app pages now extend `letter/base_app.html`.
- **Stored XSS.** `script.js` now escapes all user text before inserting it into the page (`escapeHtml`). Only bare `<span>` tags are allowed in the hero headline. Both views pass config via `json_script` instead of `|safe`.
- **Hard-coded `SECRET_KEY`, `DEBUG`, and `ALLOWED_HOSTS`.** These now come from environment variables, with the old values as local-dev defaults. `ALLOWED_HOSTS` defaults to `127.0.0.1,localhost` instead of `*`.
- **The admin password was printed by `run.bat` and `run.ps1`.** It has been removed from both. Both scripts now use `.venv` if it exists and run `migrate` before starting.
- **`.gitignore` was UTF-16, so git ignored it.** It has been re-saved as UTF-8, `.venv/` has been added, and the committed `.pyc` files are untracked.
- **The root README was empty.** It now has a short quick start and a link to `doc/`.
- **`seed_letter` imported seed data from `views.py`.** The seed data moved to `letter/seed_data.py`.
- **Duplicate and mid-file imports in `views.py`.** Cleaned up.
- **The legacy heart counter had a race condition.** It now uses an atomic `F()` update.
