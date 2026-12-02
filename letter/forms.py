from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

from .models import Letter, LetterMedia, LetterReason


class RegisterForm(UserCreationForm):

    email = forms.EmailField(required=True)

    class Meta:
        model = User
        fields = [
            "username",
            "email",
            "password1",
            "password2",
        ]

    def clean_email(self):
        email = self.cleaned_data["email"]

        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError(
                "This email is already registered."
            )

        return email


class LetterForm(forms.ModelForm):

    # Sections shown on the create/edit page, in order.
    FIELDSETS = [
        ("Who is it for?", ["letter_type", "sender_name", "recipient_name", "anniversary_date"]),
        ("Top of the page", ["site_title", "hero_headline", "hero_tagline"]),
        ("The letter", ["letter_title", "letter_date", "salutation", "body_paragraphs", "closing", "signature"]),
        ("Music & video labels", ["music_title", "music_artist", "video_title"]),
    ]

    def fieldsets(self):
        for title, names in self.FIELDSETS:
            yield title, [self[name] for name in names]

    class Meta:
        model = Letter

        fields = [
            "letter_type",
            "sender_name",
            "recipient_name",
            "anniversary_date",
            "site_title",
            "hero_headline",
            "hero_tagline",
            "letter_title",
            "letter_date",
            "salutation",
            "body_paragraphs",
            "closing",
            "signature",
            "music_title",
            "music_artist",
            "video_title",
        ]

        widgets = {
            "anniversary_date": forms.DateInput(
                attrs={"type": "date"}
            ),

            "hero_tagline": forms.Textarea(
                attrs={"rows": 3}
            ),

            "body_paragraphs": forms.Textarea(
                attrs={"rows": 8}
            ),
        }

        labels = {
            "anniversary_date": "Special date",
            "site_title": "Browser tab title",
            "letter_date": "Date line on the letter",
            "body_paragraphs": "Letter text",
            "music_title": "Song title",
            "music_artist": "Song artist",
            "video_title": "Video heading",
        }

        help_texts = {
            "anniversary_date": "Optional. Powers the live counter on the letter.",
            "site_title": "Shown in the browser tab.",
            "hero_headline": "Big heading at the top of the page.",
            "hero_tagline": "Short line under the heading. Optional.",
            "letter_date": 'Free text, e.g. "14 February 2026" or "Today and always". Optional.',
            "body_paragraphs": "Leave an empty line between paragraphs.",
            "music_title": "Shown on the music player. Upload the song file below after saving.",
            "music_artist": "Shown under the song title on the player.",
            "video_title": "Heading above the video. Upload the video file below after saving.",
        }


class MediaUploadForm(forms.ModelForm):

    class Meta:
        model = LetterMedia

        fields = [
            "media_type",
            "file",
            "caption",
            "date",
            "order",
        ]


LetterReasonFormSet = forms.inlineformset_factory(
    Letter,
    LetterReason,
    fields=["icon", "title", "description", "order"],
    widgets={
        "description": forms.Textarea(attrs={"rows": 2}),
    },
    extra=3,
    can_delete=True,
)
