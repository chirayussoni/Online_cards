import json
from django.shortcuts import render, redirect
from django.http import JsonResponse
from django.views.decorators.csrf import ensure_csrf_cookie
from django.core.serializers.json import DjangoJSONEncoder
from .models import LoveLetterConfig, Photo, ReasonWhyILoveYou, HeartClickCount
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth import logout
from .models import Letter
from django.contrib import messages
from django.shortcuts import get_object_or_404

from django.views.decorators.http import require_POST

from .forms import MediaUploadForm, RegisterForm
from pathlib import Path
from django.urls import reverse

from .models import Letter, LetterMedia, LetterReason
DEFAULT_PHOTOS = [
    {
        "url": "photos/memory1.jpg", 
        "caption": "Our first trip by the water",
        "date": "Spring 2023",
        "order": 1
    },
    {
        "url": "photos/memory2.jpg",
        "caption": "That sunset we promised never to forget",
        "date": "Summer 2023",
        "order": 2
    },
    {
        "url": "photos/memory3.jpg",
        "caption": "The evening we laughed until tears came",
        "date": "Autumn 2024",
        "order": 3
    },
    {
        "url": "photos/memory4.jpg",
        "caption": "Cozy hot chocolate on a rainy Sunday",
        "date": "Winter 2024",
        "order": 4
    },
    {
        "url": "photos/memory5.jpg",
        "caption": "Dancing in the kitchen when nobody was watching",
        "date": "Spring 2025",
        "order": 5
    },
    {
        "url": "photos/memory6.jpg",
        "caption": "Every adventure is sweeter with you",
        "date": "Always",
        "order": 6
    }
]

DEFAULT_REASONS = [
    {
        "icon": "✨",
        "title": "Your Contagious Laugh",
        "description": "The way your entire face lights up whenever something truly tickles your funny bone.",
        "order": 1
    },
    {
        "icon": "☕",
        "title": "Our Quiet Mornings",
        "description": "Sharing morning coffee in comfortable silence, knowing we understand each other without words.",
        "order": 2
    },
    {
        "icon": "🤝",
        "title": "Your Unfailing Kindness",
        "description": "How deeply and gently you care for everyone around you, always making people feel seen.",
        "order": 3
    },
    {
        "icon": "🌟",
        "title": "Your Big Dreams",
        "description": "Your fierce determination and the passion you pour into everything you set your heart on.",
        "order": 4
    },
    {
        "icon": "🌧️",
        "title": "Comfort in the Storms",
        "description": "The calm sanctuary you provide whenever the outside world gets overwhelming.",
        "order": 5
    },
    {
        "icon": "♾️",
        "title": "Simply Being You",
        "description": "Because out of eight billion souls on this earth, it was your heart mine fell hopelessly in love with.",
        "order": 6
    }
]

HEART_MILESTONES = {
    1: "You sent your first love spark! ♥",
    5: "5 loves! Feeling warmer already.",
    10: "10 loves! You make my heart flutter.",
    25: "25 loves! Sending you a million warm hugs.",
    50: "50 loves! That's a whole constellation of fondness.",
    100: "100 loves! You are my infinite favorite person!"
}

def ensure_seed_data():
    """Ensure baseline initial records exist so the page renders beautifully immediately."""
    config = LoveLetterConfig.get_solo()
    
    if not Photo.objects.exists():
        for p in DEFAULT_PHOTOS:
            Photo.objects.create(
                caption=p["caption"],
                date=p["date"],
                image_url=p["url"],
                order=p["order"]
            )
            
    if not ReasonWhyILoveYou.objects.exists():
        for r in DEFAULT_REASONS:
            ReasonWhyILoveYou.objects.create(
                icon=r["icon"],
                title=r["title"],
                description=r["description"],
                order=r["order"]
            )
            
    HeartClickCount.get_solo()
    return config

def public_letter(request, slug):

    letter = get_object_or_404(
        Letter,
        slug=slug,
        status="PUBLISHED"
    )

    photos = LetterMedia.objects.filter(
        letter=letter,
        media_type="PHOTO"
    )

    audio = LetterMedia.objects.filter(
        letter=letter,
        media_type="AUDIO"
    ).first()

    video = LetterMedia.objects.filter(
        letter=letter,
        media_type="VIDEO"
    ).first()

    reasons = LetterReason.objects.filter(letter=letter)

    config_dict = {
        "recipientName": letter.recipient_name,
        "senderName": letter.sender_name,
        "anniversaryDate": str(letter.anniversary_date or ""),
        "siteTitle": letter.site_title,
        "heroHeadline": letter.hero_headline,
        "heroTagline": letter.hero_tagline,

        "letter": {
            "title": letter.letter_title,
            "date": str(letter.letter_date or ""),
            "salutation": letter.salutation,
            "bodyParagraphs": letter.get_paragraphs(),
            "closing": letter.closing,
            "signature": letter.signature,
        },

        "photos": [
            {
                "url": photo.file.url,
                "caption": photo.caption,
                "date": str(photo.date or ""),
            }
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
            {
                "icon": reason.icon,
                "title": reason.title,
                "description": reason.description,
            }
            for reason in reasons
        ],

        "currentHeartCount": letter.heart_count,

        "heartUrl": reverse(
            "letter:heart_click",
            kwargs={"slug": letter.slug}
        ),
    }

    return render(
        request,
        "letter/public_letter.html",
        {"config_dict": config_dict}
    )

@ensure_csrf_cookie
def index(request):
    config = ensure_seed_data()
    photos = Photo.objects.all().order_by("order", "id")
    reasons = ReasonWhyILoveYou.objects.all().order_by("order", "id")
    heart = HeartClickCount.get_solo()

    # Build JSON configuration for frontend scripts
    photos_data = [
        {
            "url": p.get_url(),
            "caption": p.caption,
            "date": p.date
        }
        for p in photos
    ]

    reasons_data = [
        {
            "icon": r.icon,
            "title": r.title,
            "description": r.description
        }
        for r in reasons
    ]

    anniversary_iso = config.anniversary_date.strftime("%Y-%m-%dT%H:%M:%S")

    config_dict = {
        "recipientName": config.recipient_name,
        "senderName": config.sender_name,
        "anniversaryDate": anniversary_iso,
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
        "photos": photos_data,
        "music": {
            "title": config.music_title,
            "artist": config.music_artist,
            "url": config.get_music_src()
        },
        "video": {
            "title": config.video_title,
            "url": config.get_video_src()
        },
        "reasonsWhyILoveYou": reasons_data,
        "heartMilestones": HEART_MILESTONES,
        "currentHeartCount": heart.count
    }

    context = {
        "config": config,
        "paragraphs": config.get_paragraphs(),
        "photos": photos,
        "reasons": reasons,
        "heart_count": heart.count,
        "config_json": json.dumps(config_dict, cls=DjangoJSONEncoder)
    }

    return render(request, "letter/index.html", context)



def api_heart_click(request):
    """API endpoint to record or fetch heart button clicks."""
    heart = HeartClickCount.get_solo()
    if request.method == "POST":
        heart.count += 1
        heart.save(update_fields=["count", "updated_at"])
    
    milestone_msg = HEART_MILESTONES.get(heart.count, "")
    if not milestone_msg and heart.count > 0 and heart.count % 10 == 0:
        milestone_msg = f"You've sent {heart.count} hearts! My heart is overflowing."

    return JsonResponse({
        "status": "ok",
        "count": heart.count,
        "milestone": milestone_msg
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

    return render(
        request,
        "letter/register.html",
        {"form": form}
    )
@login_required
def dashboard(request):

    letters = Letter.objects.filter(
        owner=request.user
    )

    return render(
        request,
        "letter/dashboard.html",
        {"letters": letters}
    )
from .forms import LetterForm


@login_required
def create_letter(request):

    if request.method == "POST":

        form = LetterForm(request.POST)

        if form.is_valid():

            letter = form.save(commit=False)

            # Assign the logged-in user
            letter.owner = request.user

            # Keep it unpublished initially
            letter.status = "DRAFT"

            letter.save()

            messages.success(
                request,
                "Your letter has been created!"
            )

            return redirect(
                "letter:dashboard"
            )

    else:
        form = LetterForm()

    return render(
        request,
        "letter/create_letter.html",
        {"form": form}
    )

@login_required
def edit_letter(request, pk):

    letter = get_object_or_404(
        Letter,
        pk=pk,
        owner=request.user
    )

    if request.method == "POST":

        form = LetterForm(
            request.POST,
            instance=letter
        )

        if form.is_valid():
            form.save()

            messages.success(
                request,
                "Letter updated successfully."
            )

            return redirect("letter:dashboard")

    else:
        form = LetterForm(instance=letter)

    return render(
        request,
        "letter/create_letter.html",
        {
            "form": form,
            "letter": letter
        }
    )


@login_required
@require_POST
def upload_letter_media(request, pk):

    letter = get_object_or_404(
        Letter,
        pk=pk,
        owner=request.user
    )

    form = MediaUploadForm(request.POST, request.FILES)

    if not form.is_valid():
        return JsonResponse(
            {"error": form.errors},
            status=400
        )

    media_type = form.cleaned_data["media_type"]
    uploaded_file = form.cleaned_data["file"]

    allowed_extensions = {
        "PHOTO": {".jpg", ".jpeg", ".png", ".webp"},
        "AUDIO": {".mp3", ".wav", ".m4a", ".ogg"},
        "VIDEO": {".mp4", ".webm", ".mov"},
    }

    max_sizes = {
        "PHOTO": 10 * 1024 * 1024,
        "AUDIO": 20 * 1024 * 1024,
        "VIDEO": 100 * 1024 * 1024,
    }

    extension = Path(uploaded_file.name).suffix.lower()

    if extension not in allowed_extensions[media_type]:
        return JsonResponse(
            {"error": "Unsupported file extension."},
            status=400
        )

    if uploaded_file.size > max_sizes[media_type]:
        return JsonResponse(
            {"error": "File size exceeds the allowed limit."},
            status=400
        )

    media = form.save(commit=False)
    media.letter = letter
    media.save()

    return JsonResponse({
        "status": "success",
        "media_id": media.id,
        "url": media.file.url,
        "media_type": media.media_type,
    })
