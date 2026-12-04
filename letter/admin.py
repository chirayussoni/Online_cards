from django.contrib import admin
from .models import (
    HeartClickCount,
    Letter,
    LetterMedia,
    LetterQuestion,
    LetterReason,
    LetterTimelineEvent,
    LoveLetterConfig,
    Photo,
    ReasonWhyILoveYou,
)

@admin.register(LoveLetterConfig)
class LoveLetterConfigAdmin(admin.ModelAdmin):
    fieldsets = (
        ("Names & Hero", {
            "fields": ("recipient_name", "sender_name", "site_title", "hero_headline", "hero_tagline", "anniversary_date")
        }),
        ("The Love Letter", {
            "fields": ("letter_title", "letter_date", "salutation", "body_paragraphs", "closing", "signature")
        }),
        ("Music Soundtrack", {
            "fields": ("music_title", "music_artist", "music_file", "music_url")
        }),
        ("Video Keepsake", {
            "fields": ("video_title", "video_file", "video_url")
        }),
    )

    def has_add_permission(self, request):
        # Enforce singleton pattern in admin
        return not LoveLetterConfig.objects.exists()

@admin.register(Photo)
class PhotoAdmin(admin.ModelAdmin):
    list_display = ("caption", "date", "order", "image_file", "image_url")
    list_editable = ("order",)
    search_fields = ("caption", "date")

@admin.register(ReasonWhyILoveYou)
class ReasonWhyILoveYouAdmin(admin.ModelAdmin):
    list_display = ("title", "icon", "order")
    list_editable = ("order",)
    search_fields = ("title", "description")

@admin.register(HeartClickCount)
class HeartClickCountAdmin(admin.ModelAdmin):
    list_display = ("count", "updated_at")


class LetterMediaInline(admin.TabularInline):
    model = LetterMedia
    extra = 0


class LetterReasonInline(admin.TabularInline):
    model = LetterReason
    extra = 0


class LetterTimelineInline(admin.TabularInline):
    model = LetterTimelineEvent
    extra = 0


class LetterQuestionInline(admin.StackedInline):
    model = LetterQuestion
    extra = 0


@admin.register(Letter)
class LetterAdmin(admin.ModelAdmin):
    list_display = ("__str__", "owner", "letter_type", "status", "heart_count", "created_at")
    list_filter = ("status", "letter_type")
    search_fields = ("sender_name", "recipient_name", "letter_title", "owner__username", "slug")
    readonly_fields = ("slug", "created_at", "updated_at", "published_at")
    inlines = [LetterReasonInline, LetterTimelineInline, LetterQuestionInline, LetterMediaInline]


@admin.register(LetterMedia)
class LetterMediaAdmin(admin.ModelAdmin):
    list_display = ("letter", "media_type", "file", "order", "uploaded_at")
    list_filter = ("media_type",)


@admin.register(LetterReason)
class LetterReasonAdmin(admin.ModelAdmin):
    list_display = ("title", "letter", "icon", "order")
    search_fields = ("title", "description")
