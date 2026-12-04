import json

from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

from .models import Letter, LetterMedia, LetterQuestion, LetterReason, LetterTimelineEvent

MAX_LIST_ITEMS = 50
MAX_QUESTION_OPTIONS = 8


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


def _text(value, max_length):
    return str(value if value is not None else "").strip()[:max_length]


def _load_list(raw, label):
    try:
        items = json.loads(raw or "[]")
    except ValueError:
        raise forms.ValidationError(f"Couldn't read the {label}. Please try again.")
    if not isinstance(items, list) or not all(isinstance(item, dict) for item in items):
        raise forms.ValidationError(f"Couldn't read the {label}. Please try again.")
    if len(items) > MAX_LIST_ITEMS:
        raise forms.ValidationError(f"Too many {label} (the limit is {MAX_LIST_ITEMS}).")
    return items


class LetterForm(forms.ModelForm):
    """The letter editor: model fields plus the reasons, timeline and questions lists.

    The three lists are edited in the browser (static/letter/js/editor.js) and posted
    as JSON in hidden fields; they are validated here and saved by save_lists().
    """

    reasons_json = forms.CharField(required=False, widget=forms.HiddenInput)
    timeline_json = forms.CharField(required=False, widget=forms.HiddenInput)
    questions_json = forms.CharField(required=False, widget=forms.HiddenInput)

    # Sections shown on the create/edit page, in order.
    FIELDSETS = [
        ("Who is it for?", ["letter_type", "sender_name", "recipient_name", "anniversary_date", "site_title"]),
        ("Welcome card", ["welcome_heading", "welcome_intro"]),
        ("The letter", ["letter_title", "letter_date", "salutation", "body_paragraphs", "closing", "signature"]),
        ("Heart challenge & final surprise", ["heart_target", "final_heading", "final_message"]),
        ("Music & memories", ["music_title", "music_artist", "video_title"]),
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
            "welcome_heading",
            "welcome_intro",
            "letter_title",
            "letter_date",
            "salutation",
            "body_paragraphs",
            "closing",
            "signature",
            "heart_target",
            "final_heading",
            "final_message",
            "music_title",
            "music_artist",
            "video_title",
        ]

        widgets = {
            "anniversary_date": forms.DateInput(
                attrs={"type": "date"}
            ),

            "welcome_intro": forms.Textarea(
                attrs={"rows": 3}
            ),

            "body_paragraphs": forms.Textarea(
                attrs={"rows": 8}
            ),

            "heart_target": forms.NumberInput(
                attrs={"min": 1, "max": 100}
            ),

            "final_message": forms.Textarea(
                attrs={"rows": 3}
            ),
        }

        labels = {
            "anniversary_date": "Special date",
            "site_title": "Browser tab title",
            "letter_date": "Date line on the letter",
            "body_paragraphs": "Letter text",
            "heart_target": "Heart taps needed",
            "music_title": "Song title",
            "music_artist": "Song artist",
            "video_title": "Memories heading",
        }

        help_texts = {
            "anniversary_date": "Optional. Shows a live counter on the last screen.",
            "site_title": "Shown in the browser tab.",
            "welcome_heading": 'Typed out on the first screen. Leave empty for "Hello, <recipient name>".',
            "welcome_intro": "A short paragraph under the heading. Optional.",
            "letter_date": 'Free text, e.g. "14 February 2026" or "Today and always". Optional.',
            "body_paragraphs": "Leave an empty line between paragraphs.",
            "heart_target": "How many taps fill the heart (1–100).",
            "final_heading": "Big heading on the last screen.",
            "final_message": "Shown on the last screen, under the heading.",
            "music_title": "Shown on the music player. Upload the song file after saving.",
            "music_artist": "Shown under the song title on the player.",
            "video_title": 'Heading of the Memories card that opens your photo and video collage. Leave empty for "Our Memories".',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance.pk:
            self.initial["reasons_json"] = json.dumps([
                {"icon": r.icon, "title": r.title, "description": r.description}
                for r in self.instance.reasons.all()
            ])
            self.initial["timeline_json"] = json.dumps([
                {"icon": t.icon, "date_label": t.date_label, "title": t.title, "description": t.description}
                for t in self.instance.timeline.all()
            ])
            self.initial["questions_json"] = json.dumps([
                {
                    "question": q.question,
                    "options": q.options,
                    "is_quiz": q.is_quiz,
                    "correct_index": q.correct_index,
                    "correct_feedback": q.correct_feedback,
                    "wrong_feedback": q.wrong_feedback,
                }
                for q in self.instance.questions.all()
            ])

    def clean_reasons_json(self):
        reasons = []
        for item in _load_list(self.cleaned_data.get("reasons_json"), "reasons"):
            title = _text(item.get("title"), 255)
            if title:
                reasons.append({
                    "icon": _text(item.get("icon"), 20) or "✨",
                    "title": title,
                    "description": _text(item.get("description"), 2000),
                })
        return reasons

    def clean_timeline_json(self):
        events = []
        for item in _load_list(self.cleaned_data.get("timeline_json"), "timeline events"):
            title = _text(item.get("title"), 255)
            if title:
                events.append({
                    "icon": _text(item.get("icon"), 20) or "💞",
                    "date_label": _text(item.get("date_label"), 100),
                    "title": title,
                    "description": _text(item.get("description"), 2000),
                })
        return events

    def clean_questions_json(self):
        questions = []
        for item in _load_list(self.cleaned_data.get("questions_json"), "questions"):
            question = _text(item.get("question"), 500)
            raw_options = item.get("options") if isinstance(item.get("options"), list) else []
            options = [_text(option, 200) for option in raw_options][:MAX_QUESTION_OPTIONS]
            options = [option for option in options if option]
            if not question or not options:
                continue

            is_quiz = item.get("is_quiz") is True
            correct_index = item.get("correct_index")
            if not is_quiz or not isinstance(correct_index, int) or not 0 <= correct_index < len(options):
                correct_index = None

            questions.append({
                "question": question,
                "options": options,
                "is_quiz": is_quiz,
                "correct_index": correct_index,
                "correct_feedback": _text(item.get("correct_feedback"), 300),
                "wrong_feedback": _text(item.get("wrong_feedback"), 300) if is_quiz else "",
            })
        return questions

    def save_lists(self, letter):
        """Replace the letter's reasons, timeline events and questions with the submitted lists."""
        letter.reasons.all().delete()
        LetterReason.objects.bulk_create(
            LetterReason(letter=letter, order=i, **item)
            for i, item in enumerate(self.cleaned_data["reasons_json"])
        )
        letter.timeline.all().delete()
        LetterTimelineEvent.objects.bulk_create(
            LetterTimelineEvent(letter=letter, order=i, **item)
            for i, item in enumerate(self.cleaned_data["timeline_json"])
        )
        letter.questions.all().delete()
        LetterQuestion.objects.bulk_create(
            LetterQuestion(letter=letter, order=i, **item)
            for i, item in enumerate(self.cleaned_data["questions_json"])
        )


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

        labels = {
            "date": "Date label",
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # No blank "Select an option": uploads default to a photo
        self.fields["media_type"].choices = LetterMedia.MEDIA_TYPES
        self.fields["media_type"].initial = "PHOTO"
