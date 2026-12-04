from pathlib import Path

from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.db.models import F
from django.http import Http404, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.http import require_POST

from .forms import LetterForm, MediaUploadForm, RegisterForm
from .models import Letter, LetterMedia
from .seed_data import DEMO_LETTER, get_milestone_message

ALLOWED_EXTENSIONS = {
    "PHOTO": {".jpg", ".jpeg", ".png", ".webp"},
    "AUDIO": {".mp3", ".wav", ".m4a", ".ogg"},
    "VIDEO": {".mp4", ".webm", ".mov"},
}

MAX_UPLOAD_SIZES = {
    "PHOTO": 10 * 1024 * 1024,
    "AUDIO": 20 * 1024 * 1024,
    "VIDEO": 100 * 1024 * 1024,
}

LANDING_FEATURES = [
    {"icon": "💌", "title": "An envelope to open", "text": "Your words unfold from a wax-sealed envelope."},
    {"icon": "💗", "title": "A little journey", "text": "Welcome, a playful question, your letter, then the surprises."},
    {"icon": "📷", "title": "A memories collage", "text": "Your photos and videos, scattered like polaroids, with your song playing."},
    {"icon": "⏳", "title": "A live counter", "text": "Days together, or a countdown to the big day."},
    {"icon": "💖", "title": "Hearts and a quiz", "text": "They fill your heart with taps and answer your questions."},
    {"icon": "🔗", "title": "One private link", "text": "Publish when ready. Unpublish any time."},
]


def build_journey_config(letter):
    """Everything the receiver journey (static/letter/js/journey.js) needs, as plain data."""
    media = list(letter.media.all())
    audio = next((m for m in media if m.media_type == "AUDIO"), None)

    return {
        "letterType": letter.letter_type,
        "recipientName": letter.recipient_name,
        "senderName": letter.sender_name,
        "anniversaryDate": str(letter.anniversary_date or ""),
        "siteTitle": letter.site_title,
        "letter": {
            "title": letter.letter_title,
            "date": letter.letter_date,
            "salutation": letter.salutation,
            "bodyParagraphs": letter.get_paragraphs(),
            "closing": letter.closing,
            "signature": letter.signature,
        },
        # Every photo and video, in upload order, for the Memories collage
        "memories": [
            {
                "type": "video" if m.media_type == "VIDEO" else "photo",
                "url": m.file.url,
                "caption": m.caption,
                "date": m.date,
            }
            for m in media if m.media_type in ("PHOTO", "VIDEO")
        ],
        "memoriesTitle": letter.video_title,
        "music": {
            "title": letter.music_title,
            "artist": letter.music_artist,
            "url": audio.file.url if audio else "",
        },
        "reasons": [
            {"icon": r.icon, "title": r.title, "description": r.description}
            for r in letter.reasons.all()
        ],
        "welcomeHeading": letter.welcome_heading,
        "welcomeIntro": letter.welcome_intro,
        "heartTarget": letter.heart_target,
        "timeline": [
            {"icon": t.icon, "dateLabel": t.date_label, "title": t.title, "description": t.description}
            for t in letter.timeline.all()
        ],
        "questions": [
            {
                "question": q.question,
                "options": q.options,
                "isQuiz": q.is_quiz,
                "correctIndex": q.correct_index,
                "correctFeedback": q.correct_feedback,
                "wrongFeedback": q.wrong_feedback,
            }
            for q in letter.questions.all()
        ],
        "finalHeading": letter.final_heading,
        "finalMessage": letter.final_message,
    }


# ---------------------------------------------------------------------------
# Public pages
# ---------------------------------------------------------------------------

def index(request):
    return render(request, "letter/landing.html", {"features": LANDING_FEATURES})


def demo(request):
    """A sample letter so visitors can try the journey. Hearts are counted only in the browser."""
    return render(
        request,
        "letter/journey.html",
        {"config_dict": DEMO_LETTER, "page_title": DEMO_LETTER["siteTitle"]}
    )


def public_letter(request, slug):
    letter = get_object_or_404(Letter, slug=slug)

    # Drafts are only visible to their owner, as a preview.
    is_owner = request.user.is_authenticated and letter.owner_id == request.user.id
    if letter.status != "PUBLISHED" and not is_owner:
        raise Http404("Letter not found.")

    config_dict = build_journey_config(letter)
    is_preview = letter.status != "PUBLISHED"
    if not is_preview:
        config_dict["heartUrl"] = reverse("letter:heart_click", kwargs={"slug": letter.slug})

    return render(
        request,
        "letter/journey.html",
        {
            "config_dict": config_dict,
            "letter": letter,
            "is_preview": is_preview,
            "page_title": letter.site_title or "A letter for you ♥",
        }
    )


@require_POST
def heart_click(request, slug):
    letter = get_object_or_404(Letter, slug=slug, status="PUBLISHED")
    Letter.objects.filter(pk=letter.pk).update(heart_count=F("heart_count") + 1)
    letter.refresh_from_db(fields=["heart_count"])

    return JsonResponse({
        "status": "ok",
        "count": letter.heart_count,
        "milestone": get_milestone_message(letter.heart_count)
    })


# ---------------------------------------------------------------------------
# Accounts and letter management
# ---------------------------------------------------------------------------

def register_view(request):
    if request.user.is_authenticated:
        return redirect("letter:dashboard")

    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect("letter:dashboard")
    else:
        form = RegisterForm()

    return render(request, "letter/register.html", {"form": form})


@login_required
def dashboard(request):
    letters = Letter.objects.filter(owner=request.user)
    return render(request, "letter/dashboard.html", {"letters": letters})


@login_required
def create_letter(request):
    if request.method == "POST":
        form = LetterForm(request.POST)

        if form.is_valid():
            letter = form.save(commit=False)
            letter.owner = request.user
            letter.status = "DRAFT"
            letter.save()
            form.save_lists(letter)

            messages.success(request, "Your letter has been created! Add photos, music and video below.")
            return redirect("letter:edit_letter", pk=letter.pk)
    else:
        form = LetterForm()

    return render(request, "letter/create_letter.html", {"form": form})


@login_required
def edit_letter(request, pk):
    letter = get_object_or_404(Letter, pk=pk, owner=request.user)

    if request.method == "POST":
        form = LetterForm(request.POST, instance=letter)

        if form.is_valid():
            form.save()
            form.save_lists(letter)
            messages.success(request, "Letter updated successfully.")
            return redirect("letter:edit_letter", pk=letter.pk)
    else:
        form = LetterForm(instance=letter)

    return render(
        request,
        "letter/create_letter.html",
        {
            "form": form,
            "letter": letter,
            "media_items": letter.media.all(),
            "media_form": MediaUploadForm(),
        }
    )


@login_required
@require_POST
def toggle_publish(request, pk):
    letter = get_object_or_404(Letter, pk=pk, owner=request.user)

    if letter.status == "PUBLISHED":
        letter.status = "DRAFT"
        messages.success(request, "Letter unpublished. Its link no longer works for others.")
    else:
        letter.status = "PUBLISHED"
        if letter.published_at is None:
            letter.published_at = timezone.now()
        messages.success(request, "Letter published! Share its link with your special someone.")

    letter.save(update_fields=["status", "published_at", "updated_at"])
    return redirect("letter:dashboard")


@login_required
@require_POST
def delete_letter(request, pk):
    letter = get_object_or_404(Letter, pk=pk, owner=request.user)
    for media in letter.media.all():
        media.file.delete(save=False)
    letter.delete()
    messages.success(request, "Letter deleted.")
    return redirect("letter:dashboard")


@login_required
@require_POST
def upload_letter_media(request, pk):
    letter = get_object_or_404(Letter, pk=pk, owner=request.user)

    form = MediaUploadForm(request.POST, request.FILES)
    if not form.is_valid():
        return JsonResponse({"error": form.errors}, status=400)

    media_type = form.cleaned_data["media_type"]
    uploaded_file = form.cleaned_data["file"]

    extension = Path(uploaded_file.name).suffix.lower()
    if extension not in ALLOWED_EXTENSIONS[media_type]:
        return JsonResponse({"error": "Unsupported file extension."}, status=400)

    if uploaded_file.size > MAX_UPLOAD_SIZES[media_type]:
        return JsonResponse({"error": "File size exceeds the allowed limit."}, status=400)

    media = form.save(commit=False)
    media.letter = letter
    media.save()

    return JsonResponse({
        "status": "success",
        "media_id": media.id,
        "url": media.file.url,
        "media_type": media.media_type,
    })


@login_required
@require_POST
def delete_letter_media(request, pk, media_id):
    media = get_object_or_404(LetterMedia, pk=media_id, letter__pk=pk, letter__owner=request.user)
    media.file.delete(save=False)
    media.delete()
    messages.success(request, "File removed.")
    return redirect("letter:edit_letter", pk=pk)
