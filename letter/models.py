from django.db import models
from django.core.validators import MaxValueValidator, MinValueValidator
from django.utils import timezone
import datetime
import uuid
from pathlib import Path
from django.conf import settings
from django.urls import reverse

class LoveLetterConfig(models.Model):
    recipient_name = models.CharField(max_length=200, default="My Dearest [Name]")
    sender_name = models.CharField(max_length=200, default="Forever Yours, [Your Name]")
    anniversary_date = models.DateTimeField(
        default=timezone.datetime(2023, 2, 14, 0, 0, 0, tzinfo=datetime.timezone.utc),
        help_text="Date to compute days/hours/minutes together"
    )
    site_title = models.CharField(max_length=200, default="A Love Letter for You ♥")
    hero_headline = models.CharField(max_length=300, default="For My Dearest, <span>Forever & Always</span>")
    hero_tagline = models.TextField(
        default='"Every single moment spent by your side is my favorite memory, and every tomorrow with you is my sweetest dream."'
    )
    
    # Letter details
    letter_title = models.CharField(max_length=200, default="To the Love of My Life")
    letter_date = models.CharField(max_length=100, default="Today and Everyday")
    salutation = models.CharField(max_length=200, default="My Dearest Darling,")
    body_paragraphs = models.TextField(
        help_text="Paragraphs of the letter. Separate paragraphs with a blank line.",
        default=(
            "From the very first moment our worlds intertwined, you introduced a quiet, luminous magic into my everyday life. "
            "Before you, days passed in simple rhythms; with you, every sunrise carries the promise of laughter, and every quiet evening feels like coming home.\n\n"
            "I adore the way your eyes crinkle when you genuinely laugh, the effortless comfort of our shared silences, and the way your hand fits so naturally into mine. "
            "You inspire me to be kinder, to dream larger, and to cherish the gentle, fleeting wonders of this world.\n\n"
            "No matter where the winding currents of life guide us, please know this certainty: my heart has found its anchor in you. "
            "Thank you for your warmth, your boundless patience, and for loving me just as I am."
        )
    )
    closing = models.CharField(max_length=200, default="With all my love and devotion,")
    signature = models.CharField(max_length=200, default="Forever Yours")

    # Audio & Video
    music_title = models.CharField(max_length=200, default="Our Favorite Melody")
    music_artist = models.CharField(max_length=200, default="Acoustic Serenade")
    music_file = models.FileField(upload_to="audio/", blank=True, null=True)
    music_url = models.CharField(max_length=500, blank=True, default="")

    video_title = models.CharField(max_length=200, default="A Glimpse of Us")
    video_file = models.FileField(upload_to="video/", blank=True, null=True)
    video_url = models.CharField(max_length=500, blank=True, default="")

    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Love Letter Configuration"
        verbose_name_plural = "Love Letter Configuration"

    def __str__(self):
        return f"Configuration for {self.recipient_name}"

    def get_paragraphs(self):
        paragraphs = [p.strip() for p in self.body_paragraphs.replace("\r\n", "\n").split("\n\n") if p.strip()]
        return paragraphs

    def get_music_src(self):
        if self.music_file:
            return self.music_file.url
        return self.music_url or ""

    def get_video_src(self):
        if self.video_file:
            return self.video_file.url
        return self.video_url or ""

    @classmethod
    def get_solo(cls):
        obj, created = cls.objects.get_or_create(id=1)
        return obj


class Photo(models.Model):
    caption = models.CharField(max_length=255)
    date = models.CharField(max_length=100, blank=True, default="")
    image_file = models.FileField(upload_to="photos/", blank=True, null=True)
    image_url = models.CharField(max_length=500, blank=True, default="")
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order", "id"]

    def __str__(self):
        return self.caption

    def get_url(self):
        if self.image_file:
            return self.image_file.url
        return self.image_url or ""


class ReasonWhyILoveYou(models.Model):
    icon = models.CharField(max_length=20, default="✨")
    title = models.CharField(max_length=255)
    description = models.TextField()
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order", "id"]
        verbose_name = "Reason Why I Love You"
        verbose_name_plural = "Reasons Why I Love You"

    def __str__(self):
        return self.title


class HeartClickCount(models.Model):
    count = models.PositiveIntegerField(default=0)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.count} loves sent"

    @classmethod
    def get_solo(cls):
        obj, created = cls.objects.get_or_create(id=1)
        return obj

def generate_letter_slug():
    return uuid.uuid4().hex


class Letter(models.Model):

    LETTER_TYPES = [
        ("LOVE", "Love"),
        ("SORRY", "Sorry"),
        ("BIRTHDAY", "Birthday"),
        ("ANNIVERSARY", "Anniversary"),
        ("OTHER", "Other"),
    ]

    STATUS_CHOICES = [
        ("DRAFT", "Draft"),
        ("PUBLISHED", "Published"),
    ]

    # Owner of this letter
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="letters"
    )

    # Unique public URL identifier
    slug = models.CharField(
        max_length=32,
        unique=True,
        default=generate_letter_slug,
        editable=False
    )

    # Letter information
    letter_type = models.CharField(
        max_length=20,
        choices=LETTER_TYPES,
        default="LOVE"
    )

    status = models.CharField(
        max_length=15,
        choices=STATUS_CHOICES,
        default="DRAFT"
    )

    # Couple information
    sender_name = models.CharField(max_length=200)
    recipient_name = models.CharField(max_length=200)

    anniversary_date = models.DateField(
        null=True,
        blank=True
    )

    # Hero section
    site_title = models.CharField(
        max_length=200,
        default="A Love Letter for You"
    )

    hero_headline = models.CharField(
        max_length=300,
        default="For My Dearest, Forever & Always"
    )

    hero_tagline = models.TextField(blank=True)

    # Main letter
    letter_title = models.CharField(max_length=200)
    letter_date = models.CharField(
        max_length=100,
        blank=True
    )

    salutation = models.CharField(
        max_length=200,
        blank=True
    )

    body_paragraphs = models.TextField()

    closing = models.CharField(
        max_length=200,
        blank=True
    )

    signature = models.CharField(
        max_length=200,
        blank=True
    )

    # Music and video titles
    music_title = models.CharField(
        max_length=200,
        blank=True
    )

    music_artist = models.CharField(
        max_length=200,
        blank=True
    )

    video_title = models.CharField(
        max_length=200,
        blank=True
    )

    # Initial template identifier
    template_key = models.CharField(
        max_length=100,
        default="classic"
    )

    # Individual interaction counter
    heart_count = models.PositiveIntegerField(default=0)

    # Receiver journey: welcome card, heart challenge and final screen
    welcome_heading = models.CharField(max_length=300, blank=True)
    welcome_intro = models.TextField(blank=True)
    heart_target = models.PositiveSmallIntegerField(
        default=12,
        validators=[MinValueValidator(1), MaxValueValidator(100)]
    )
    final_heading = models.CharField(
        max_length=300,
        blank=True,
        default="You Are My Forever"
    )
    final_message = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    published_at = models.DateTimeField(
        null=True,
        blank=True
    )

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.sender_name} → {self.recipient_name}"

    def get_absolute_url(self):
        return reverse(
            "letter:public_letter",
            kwargs={"slug": self.slug}
        )

    def get_paragraphs(self):
        return [
            p.strip()
            for p in self.body_paragraphs.replace(
                "\r\n", "\n"
            ).split("\n\n")
            if p.strip()
        ]

def letter_media_upload_path(instance, filename):
    return (
        f"letters/{instance.letter_id}/"
        f"{instance.media_type}/{filename}"
    )


class LetterMedia(models.Model):

    MEDIA_TYPES = [
        ("PHOTO", "Photo"),
        ("AUDIO", "Audio"),
        ("VIDEO", "Video"),
    ]

    letter = models.ForeignKey(
        Letter,
        on_delete=models.CASCADE,
        related_name="media"
    )

    media_type = models.CharField(
        max_length=10,
        choices=MEDIA_TYPES
    )

    file = models.FileField(
        upload_to=letter_media_upload_path
    )

    caption = models.CharField(
        max_length=255,
        blank=True
    )

    date = models.CharField(
        max_length=100,
        blank=True
    )

    order = models.PositiveIntegerField(default=0)

    uploaded_at = models.DateTimeField(
        auto_now_add=True
    )

    class Meta:
        ordering = ["order", "id"]

    def __str__(self):
        return f"{self.letter} - {self.media_type}"

    @property
    def filename(self):
        return Path(self.file.name).name

class LetterReason(models.Model):

    letter = models.ForeignKey(
        Letter,
        on_delete=models.CASCADE,
        related_name="reasons"
    )

    icon = models.CharField(max_length=20, default="✨")
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True)

    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order", "id"]

    def __str__(self):
        return self.title


class LetterTimelineEvent(models.Model):
    """One moment in the "Our Story" step of the receiver journey."""

    letter = models.ForeignKey(
        Letter,
        on_delete=models.CASCADE,
        related_name="timeline"
    )

    icon = models.CharField(max_length=20, default="💞")
    date_label = models.CharField(max_length=100, blank=True)
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True)

    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order", "id"]

    def __str__(self):
        return self.title


class LetterQuestion(models.Model):
    """A question in the Q&A step. With is_quiz, correct_index marks the right option."""

    letter = models.ForeignKey(
        Letter,
        on_delete=models.CASCADE,
        related_name="questions"
    )

    question = models.CharField(max_length=500)
    options = models.JSONField(default=list, blank=True)
    is_quiz = models.BooleanField(default=False)
    correct_index = models.PositiveSmallIntegerField(null=True, blank=True)
    correct_feedback = models.CharField(max_length=300, blank=True)
    wrong_feedback = models.CharField(max_length=300, blank=True)

    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order", "id"]

    def __str__(self):
        return self.question
