import json
import shutil
import tempfile

from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse

from .models import Letter, LetterMedia, LetterQuestion, LetterReason, LetterTimelineEvent

TEMP_MEDIA_ROOT = tempfile.mkdtemp()


def make_letter(owner, **kwargs):
    defaults = {
        "sender_name": "Sam",
        "recipient_name": "Alex",
        "letter_title": "Hello",
        "body_paragraphs": "First paragraph.\n\nSecond paragraph.",
    }
    defaults.update(kwargs)
    return Letter.objects.create(owner=owner, **defaults)


LETTER_POST = {
    "letter_type": "LOVE",
    "sender_name": "Sam",
    "recipient_name": "Alex",
    "site_title": "For you",
    "letter_title": "Dear Alex",
    "body_paragraphs": "Hello there.",
    "heart_target": "12",
    "final_heading": "You Are My Forever",
}


class PublicPageTests(TestCase):
    def test_landing_page(self):
        response = self.client.get(reverse("letter:index"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "never forget")
        self.assertContains(response, reverse("letter:demo"))

    def test_demo_renders_journey(self):
        response = self.client.get(reverse("letter:demo"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'id="journey-config"')
        self.assertContains(response, "letter/js/journey.js")
        self.assertNotIn("heartUrl", response.context["config_dict"])


class AuthTests(TestCase):
    def test_register_logs_in_and_redirects_to_dashboard(self):
        response = self.client.post(reverse("letter:register"), {
            "username": "newuser",
            "email": "new@example.com",
            "password1": "a-Strong-pass-123",
            "password2": "a-Strong-pass-123",
        })
        self.assertRedirects(response, reverse("letter:dashboard"))

    def test_login_page_renders(self):
        self.assertEqual(self.client.get(reverse("letter:login")).status_code, 200)

    def test_dashboard_requires_login(self):
        response = self.client.get(reverse("letter:dashboard"))
        self.assertRedirects(response, f"{reverse('letter:login')}?next={reverse('letter:dashboard')}")

    def test_logout(self):
        User.objects.create_user("u", password="pw")
        self.client.login(username="u", password="pw")
        response = self.client.post(reverse("letter:logout"))
        self.assertRedirects(response, reverse("letter:login"))


class LetterFlowTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user("owner", password="pw")
        self.other = User.objects.create_user("other", password="pw")
        self.client.login(username="owner", password="pw")

    def test_create_letter_with_lists(self):
        response = self.client.post(reverse("letter:create_letter"), {
            **LETTER_POST,
            "welcome_heading": "Hi love",
            "reasons_json": json.dumps([
                {"icon": "✨", "title": "Your laugh", "description": "It lights up rooms."},
                {"icon": "", "title": "   ", "description": "dropped: no title"},
            ]),
            "timeline_json": json.dumps([
                {"icon": "☕", "date_label": "June 2023", "title": "We met", "description": ""},
            ]),
            "questions_json": json.dumps([
                {"question": "Best trip?", "options": ["Beach", " ", "Hills"], "is_quiz": True,
                 "correct_index": 1, "correct_feedback": "Yes!", "wrong_feedback": "Nope"},
                {"question": "Favourite food?", "options": ["Pizza", "Pasta"], "is_quiz": False,
                 "correct_index": 0, "correct_feedback": "Yum", "wrong_feedback": "ignored"},
                {"question": "No answers", "options": []},
            ]),
        })
        letter = Letter.objects.get()
        self.assertRedirects(response, reverse("letter:edit_letter", args=[letter.pk]))
        self.assertEqual(letter.owner, self.user)
        self.assertEqual(letter.status, "DRAFT")
        self.assertEqual(letter.welcome_heading, "Hi love")
        self.assertEqual([r.title for r in LetterReason.objects.all()], ["Your laugh"])
        self.assertEqual(LetterTimelineEvent.objects.get().date_label, "June 2023")

        quiz, opinion = LetterQuestion.objects.all()
        self.assertEqual(quiz.options, ["Beach", "Hills"])
        self.assertEqual(quiz.correct_index, 1)
        self.assertEqual(opinion.correct_index, None)
        self.assertEqual(opinion.wrong_feedback, "")

    def test_edit_replaces_lists(self):
        letter = make_letter(self.user)
        LetterReason.objects.create(letter=letter, title="Old reason")
        self.client.post(reverse("letter:edit_letter", args=[letter.pk]), {
            **LETTER_POST,
            "reasons_json": json.dumps([{"icon": "🌟", "title": "New reason", "description": ""}]),
        })
        self.assertEqual([r.title for r in letter.reasons.all()], ["New reason"])

    def test_edit_page_shows_existing_lists(self):
        letter = make_letter(self.user)
        LetterTimelineEvent.objects.create(letter=letter, title="We met")
        response = self.client.get(reverse("letter:edit_letter", args=[letter.pk]))
        self.assertEqual(json.loads(response.context["form"]["timeline_json"].value())[0]["title"], "We met")

    def test_invalid_list_json_is_rejected(self):
        response = self.client.post(reverse("letter:create_letter"), {**LETTER_POST, "reasons_json": "{not json"})
        self.assertEqual(response.status_code, 200)
        self.assertFalse(Letter.objects.exists())

    def test_heart_target_must_be_between_1_and_100(self):
        response = self.client.post(reverse("letter:create_letter"), {**LETTER_POST, "heart_target": "500"})
        self.assertEqual(response.status_code, 200)
        self.assertFalse(Letter.objects.exists())

    def test_create_page_shows_grouped_sections(self):
        response = self.client.get(reverse("letter:create_letter"))
        for heading in ["Who is it for?", "Welcome card", "The letter", "Heart challenge &amp; final surprise",
                        "Music &amp; memories", "Reasons (flip cards)", "Our story (timeline)", "Questions &amp; answers"]:
            self.assertContains(response, heading)
        self.assertContains(response, 'id="field-anniversary_date"')

    def test_dashboard_lists_only_own_letters(self):
        make_letter(self.user, recipient_name="Mine")
        make_letter(self.other, recipient_name="NotMine")
        response = self.client.get(reverse("letter:dashboard"))
        self.assertContains(response, "Mine")
        self.assertNotContains(response, "NotMine")

    def test_cannot_edit_someone_elses_letter(self):
        letter = make_letter(self.other)
        response = self.client.get(reverse("letter:edit_letter", args=[letter.pk]))
        self.assertEqual(response.status_code, 404)

    def test_publish_toggle_sets_status_and_timestamp(self):
        letter = make_letter(self.user)
        self.client.post(reverse("letter:toggle_publish", args=[letter.pk]))
        letter.refresh_from_db()
        self.assertEqual(letter.status, "PUBLISHED")
        self.assertIsNotNone(letter.published_at)

        self.client.post(reverse("letter:toggle_publish", args=[letter.pk]))
        letter.refresh_from_db()
        self.assertEqual(letter.status, "DRAFT")

    def test_delete_letter(self):
        letter = make_letter(self.user)
        self.client.post(reverse("letter:delete_letter", args=[letter.pk]))
        self.assertFalse(Letter.objects.exists())


class PublicLetterTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user("owner", password="pw")

    def test_published_letter_is_public(self):
        letter = make_letter(self.user, status="PUBLISHED")
        response = self.client.get(letter.get_absolute_url())
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'id="journey-config"')
        self.assertNotContains(response, "Draft preview")
        self.assertEqual(response.context["config_dict"]["heartUrl"], reverse("letter:heart_click", args=[letter.slug]))

    def test_journey_config_includes_lists_and_journey_text(self):
        letter = make_letter(self.user, status="PUBLISHED", welcome_heading="Hey you", heart_target=7)
        LetterTimelineEvent.objects.create(letter=letter, title="We met", date_label="2023")
        LetterQuestion.objects.create(letter=letter, question="Q?", options=["A", "B"], is_quiz=True, correct_index=1)
        config = self.client.get(letter.get_absolute_url()).context["config_dict"]
        self.assertEqual(config["welcomeHeading"], "Hey you")
        self.assertEqual(config["heartTarget"], 7)
        self.assertEqual(config["timeline"][0]["dateLabel"], "2023")
        self.assertEqual(config["questions"][0]["correctIndex"], 1)

    @override_settings(MEDIA_ROOT=TEMP_MEDIA_ROOT)
    def test_journey_config_lists_all_photos_and_videos_as_memories(self):
        letter = make_letter(self.user, status="PUBLISHED", video_title="Us")
        for media_type, name in [("PHOTO", "a.jpg"), ("VIDEO", "b.mp4"), ("AUDIO", "c.mp3"), ("VIDEO", "d.mp4")]:
            LetterMedia.objects.create(letter=letter, media_type=media_type, file=SimpleUploadedFile(name, b"x"))
        config = self.client.get(letter.get_absolute_url()).context["config_dict"]
        self.assertEqual([m["type"] for m in config["memories"]], ["photo", "video", "video"])
        self.assertEqual(config["memoriesTitle"], "Us")
        self.assertTrue(config["music"]["url"].endswith(".mp3"))

    def test_draft_hidden_from_public_but_previewable_by_owner(self):
        letter = make_letter(self.user)
        self.assertEqual(self.client.get(letter.get_absolute_url()).status_code, 404)

        self.client.login(username="owner", password="pw")
        response = self.client.get(letter.get_absolute_url())
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Draft preview")
        # Previews don't count hearts
        self.assertNotIn("heartUrl", response.context["config_dict"])

    def test_script_in_letter_text_is_escaped_in_json(self):
        letter = make_letter(self.user, status="PUBLISHED", letter_title="</script><script>alert(1)</script>")
        response = self.client.get(letter.get_absolute_url())
        self.assertNotContains(response, "<script>alert(1)</script>")

    def test_public_config_includes_letter_type(self):
        letter = make_letter(self.user, status="PUBLISHED", letter_type="BIRTHDAY")
        response = self.client.get(letter.get_absolute_url())
        self.assertEqual(response.context["config_dict"]["letterType"], "BIRTHDAY")

    def test_heart_click_increments_published_letter(self):
        letter = make_letter(self.user, status="PUBLISHED")
        url = reverse("letter:heart_click", args=[letter.slug])
        self.client.post(url)
        response = self.client.post(url)
        self.assertEqual(response.json()["count"], 2)
        letter.refresh_from_db()
        self.assertEqual(letter.heart_count, 2)

    def test_heart_click_rejects_drafts_and_get(self):
        draft = make_letter(self.user)
        self.assertEqual(self.client.post(reverse("letter:heart_click", args=[draft.slug])).status_code, 404)
        published = make_letter(self.user, status="PUBLISHED")
        self.assertEqual(self.client.get(reverse("letter:heart_click", args=[published.slug])).status_code, 405)


@override_settings(MEDIA_ROOT=TEMP_MEDIA_ROOT)
class MediaUploadTests(TestCase):
    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        shutil.rmtree(TEMP_MEDIA_ROOT, ignore_errors=True)

    def setUp(self):
        self.user = User.objects.create_user("owner", password="pw")
        self.client.login(username="owner", password="pw")
        self.letter = make_letter(self.user)
        self.url = reverse("letter:upload_letter_media", args=[self.letter.pk])

    def test_upload_photo(self):
        response = self.client.post(self.url, {
            "media_type": "PHOTO",
            "file": SimpleUploadedFile("a.jpg", b"fake-jpeg", content_type="image/jpeg"),
            "order": 0,
        })
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["media_type"], "PHOTO")
        self.assertEqual(LetterMedia.objects.count(), 1)

    def test_rejects_wrong_extension(self):
        response = self.client.post(self.url, {
            "media_type": "PHOTO",
            "file": SimpleUploadedFile("a.exe", b"x"),
            "order": 0,
        })
        self.assertEqual(response.status_code, 400)
        self.assertFalse(LetterMedia.objects.exists())

    def test_delete_media(self):
        media = LetterMedia.objects.create(
            letter=self.letter, media_type="PHOTO",
            file=SimpleUploadedFile("b.jpg", b"x"),
        )
        self.client.post(reverse("letter:delete_letter_media", args=[self.letter.pk, media.pk]))
        self.assertFalse(LetterMedia.objects.exists())
