from pathlib import Path

from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.db.models import F
from django.http import Http404, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.csrf import ensure_csrf_cookie
from django.views.decorators.http import require_POST

from .forms import LetterForm, LetterReasonFormSet, MediaUploadForm, RegisterForm
from .models import (
    HeartClickCount,
    Letter,
    LetterMedia,
    Photo,
    ReasonWhyILoveYou,
)
from .seed_data import HEART_MILESTONES, ensure_seed_data, get_milestone_message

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


# ---------------------------------------------------------------------------
# Legacy single-letter site
# ---------------------------------------------------------------------------

@ensure_csrf_cookie
def index(request):
    config = ensure_seed_data()
    photos = Photo.objects.all().order_by("order", "id")
    reasons = ReasonWhyILoveYou.objects.all().order_by("order", "id")
    heart = HeartClickCount.get_solo()

    config_dict = {
        "recipientName": config.recipient_name,
        "senderName": config.sender_name,
        "anniversaryDate": config.anniversary_date.strftime("%Y-%m-%dT%H:%M:%S"),
        "siteTitle": config.site_title,
        "heroHeadline": config.hero_headline,
        "heartUrl": reverse("letter:api_heart_click"),
        "heroTagline": config.hero_tagline,
        "letter": {
            "title": config.letter_title,
            "date": config.letter_date,
            "salutation": config.salutation,
            "bodyParagraphs": config.get_paragraphs(),
            "closing": config.closing,
            "signature": config.signature
        },
        "photos": [
            {"url": p.get_url(), "caption": p.caption, "date": p.date}
            for p in photos
        ],
        "music": {
            "title": config.music_title,
            "artist": config.music_artist,
            "url": config.get_music_src()
        },
        "video": {
            "title": config.video_title,
            "url": config.get_video_src()
        },
        "reasonsWhyILoveYou": [
            {"icon": r.icon, "title": r.title, "description": r.description}
            for r in reasons
        ],
        "heartMilestones": HEART_MILESTONES,
        "currentHeartCount": heart.count
    }

    return render(request, "letter/index.html", {"config_dict": config_dict})


def api_heart_click(request):
    """API endpoint to record or fetch heart button clicks."""
    heart = HeartClickCount.get_solo()
    if request.method == "POST":
        HeartClickCount.objects.filter(pk=heart.pk).update(count=F("count") + 1)
        heart.refresh_from_db()

    return JsonResponse({
        "status": "ok",
        "count": heart.count,
        "milestone": get_milestone_message(heart.count)
    })


# ---------------------------------------------------------------------------
# Multi-user letters
# ---------------------------------------------------------------------------

def public_letter(request, slug):
    letter = get_object_or_404(Letter, slug=slug)

    # Drafts are only visible to their owner, as a preview.
    is_owner = request.user.is_authenticated and letter.owner_id == request.user.id
    if letter.status != "PUBLISHED" and not is_owner:
        raise Http404("Letter not found.")

    photos = letter.media.filter(media_type="PHOTO")
    audio = letter.media.filter(media_type="AUDIO").first()
    video = letter.media.filter(media_type="VIDEO").first()

    config_dict = {
        "letterType": letter.letter_type,
        "recipientName": letter.recipient_name,
        "senderName": letter.sender_name,
        "anniversaryDate": str(letter.anniversary_date or ""),
        "siteTitle": letter.site_title,
        "heroHeadline": letter.hero_headline,
        "heroTagline": letter.hero_tagline,
        "letter": {
            "title": letter.letter_title,
            "date": letter.letter_date,
            "salutation": letter.salutation,
            "bodyParagraphs": letter.get_paragraphs(),
            "closing": letter.closing,
            "signature": letter.signature,
        },
        "photos": [
            {"url": photo.file.url, "caption": photo.caption, "date": photo.date}
            for photo in photos
        ],
        "music": {
            "title": letter.music_title,
            "artist": letter.music_artist,
            "url": audio.file.url if audio and audio.file else "",
        },
        "video": {
            "title": letter.video_title,
            "url": video.file.url if video and video.file else "",
        },
        "reasonsWhyILoveYou": [
            {"icon": r.icon, "title": r.title, "description": r.description}
            for r in letter.reasons.all()
        ],
        "heartMilestones": HEART_MILESTONES,
        "currentHeartCount": letter.heart_count,
        "heartUrl": reverse("letter:heart_click", kwargs={"slug": letter.slug}),
    }

    return render(
        request,
        "letter/public_letter.html",
        {"config_dict": config_dict, "letter": letter, "is_preview": letter.status != "PUBLISHED"}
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
        formset = LetterReasonFormSet(request.POST, prefix="reasons")

        if form.is_valid() and formset.is_valid():
            letter = form.save(commit=False)
            letter.owner = request.user
            letter.status = "DRAFT"
            letter.save()

            formset.instance = letter
            formset.save()

            messages.success(request, "Your letter has been created! Add photos, music and video below.")
            return redirect("letter:edit_letter", pk=letter.pk)
    else:
        form = LetterForm()
        formset = LetterReasonFormSet(prefix="reasons")

    return render(
        request,
        "letter/create_letter.html",
        {"form": form, "formset": formset}
    )


@login_required
def edit_letter(request, pk):
    letter = get_object_or_404(Letter, pk=pk, owner=request.user)

    if request.method == "POST":
        form = LetterForm(request.POST, instance=letter)
        formset = LetterReasonFormSet(request.POST, instance=letter, prefix="reasons")

        if form.is_valid() and formset.is_valid():
            form.save()
            formset.save()
            messages.success(request, "Letter updated successfully.")
            return redirect("letter:edit_letter", pk=letter.pk)
    else:
        form = LetterForm(instance=letter)
        formset = LetterReasonFormSet(instance=letter, prefix="reasons")

    return render(
        request,
        "letter/create_letter.html",
        {
            "form": form,
            "formset": formset,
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
