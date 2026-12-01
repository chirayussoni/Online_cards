
from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

from .models import Letter, LetterMedia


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
