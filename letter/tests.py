import shutil
import tempfile

from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse

from .models import HeartClickCount, Letter, LetterMedia, LetterReason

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


class LegacyPageTests(TestCase):
    def test_index_renders_with_config_and_script(self):
        response = self.client.get(reverse("letter:index"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'id="love-letter-config"')
        self.assertContains(response, "letter/js/script.js")

    def test_global_heart_click_increments(self):
        self.client.post(reverse("letter:api_heart_click"))
        response = self.client.post(reverse("letter:api_heart_click"))
        self.assertEqual(response.json()["count"], 2)
        self.assertEqual(HeartClickCount.get_solo().count, 2)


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

    def test_create_letter_with_reasons(self):
        response = self.client.post(reverse("letter:create_letter"), {
            "letter_type": "LOVE",
            "sender_name": "Sam",
            "recipient_name": "Alex",
            "site_title": "For you",
            "hero_headline": "Hi",
            "letter_title": "Dear Alex",
            "body_paragraphs": "Hello there.",
            "reasons-TOTAL_FORMS": "1",
            "reasons-INITIAL_FORMS": "0",
            "reasons-MIN_NUM_FORMS": "0",
            "reasons-MAX_NUM_FORMS": "1000",
            "reasons-0-icon": "✨",
            "reasons-0-title": "Your laugh",
            "reasons-0-description": "It lights up rooms.",
            "reasons-0-order": "0",
        })
        letter = Letter.objects.get()
        self.assertRedirects(response, reverse("letter:edit_letter", args=[letter.pk]))
        self.assertEqual(letter.owner, self.user)
        self.assertEqual(letter.status, "DRAFT")
        self.assertEqual(LetterReason.objects.get().title, "Your laugh")

    def test_create_page_shows_grouped_sections(self):
        response = self.client.get(reverse("letter:create_letter"))
        for heading in ["Who is it for?", "Top of the page", "The letter", "Music &amp; video labels"]:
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
        self.assertContains(response, 'id="love-letter-config"')
        self.assertNotContains(response, "Draft preview")

    def test_draft_hidden_from_public_but_previewable_by_owner(self):
        letter = make_letter(self.user)
        self.assertEqual(self.client.get(letter.get_absolute_url()).status_code, 404)

        self.client.login(username="owner", password="pw")
        response = self.client.get(letter.get_absolute_url())
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Draft preview")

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
