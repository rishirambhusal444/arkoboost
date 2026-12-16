from pathlib import Path
from tempfile import TemporaryDirectory

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import AdminVideo


class ProfileGuideTests(TestCase):
    def test_setup_forms_load_their_own_guide(self):
        user = get_user_model().objects.create_user(username="guide-reader")
        self.client.force_login(user)
        routes = {
            "youtube": "enter_youtube_tasks_manual",
            "facebook": "facebook_tasks_manual_enter",
            "tiktok": "tiktok_profile",
        }
        with TemporaryDirectory() as assets, self.settings(STATICFILES_DIRS=[assets]):
            folder = Path(assets) / "subscribers" / "guides"
            folder.mkdir(parents=True)
            for platform in routes:
                (folder / f"{platform}.mp4").touch()
            for platform, route in routes.items():
                with self.subTest(platform=platform):
                    response = self.client.get(reverse(f"subscribers:{route}"))
                    self.assertContains(response, f"/static/subscribers/guides/{platform}.mp4")

    def test_staff_can_save_a_tiktok_guide(self):
        from django.core.files.uploadedfile import SimpleUploadedFile

        staff = get_user_model().objects.create_user(username="staff", is_staff=True)
        self.client.force_login(staff)
        with TemporaryDirectory() as media, self.settings(MEDIA_ROOT=media):
            clip = SimpleUploadedFile("guide.mp4", b"example", content_type="video/mp4")
            response = self.client.post(reverse("subscribers:update_admin_videos"), {"task_video_file_tiktok": clip})
            self.assertEqual(response.status_code, 302)
            guide = AdminVideo.objects.get().task_video_file_tiktok
            self.assertContains(self.client.get(reverse("subscribers:tiktok_profile")), guide.url)
