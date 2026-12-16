from io import BytesIO
from json import dumps
from unittest.mock import Mock, patch

from django.test import SimpleTestCase
from django.urls import reverse

from .video_download import PlatformRedirects, VideoUnavailable, https_host


class VideoDownloadTests(SimpleTestCase):
    file_bytes = b"\x00\x00\x00\x18ftypisomvideodata"

    def request_download(self, post, metadata, file_bytes):
        script = f'<script type="application/json">{dumps(metadata)}</script>'
        page = BytesIO(script.encode())
        page.geturl = lambda: post
        video = BytesIO(file_bytes)
        video.headers = {"Content-Length": str(len(file_bytes))}
        pages = Mock()
        pages.open.return_value = page
        media = Mock()
        media.open.return_value = video
        with patch("subscribers.video_download.build_opener", side_effect=[pages, media]), \
                patch("subscribers.video_download.cache.add", return_value=True):
            response = self.client.post(reverse("subscribers:video_download_tools"), {"video_url": post})
        return response, media

    def test_matching_public_video_returns_attachment(self):
        posts = [
            ("https://www.facebook.com/reel/123/", {"id": "123", "browser_native_sd_url": "https://s.fbcdn.net/file"}),
            ("https://www.tiktok.com/@channel/video/123", {"id": "123", "video": {"downloadAddr": "https://v.tiktokcdn.com/file"}}),
        ]
        for url, record in posts:
            with self.subTest(url=url):
                unrelated = {"id": "999", "video": {"downloadAddr": "https://v.tiktokcdn.com/other"}}
                response, media = self.request_download(url, [record, unrelated], self.file_bytes)
                self.assertIn("attachment", response["Content-Disposition"])
                self.assertEqual(b"".join(response.streaming_content), self.file_bytes)
                self.assertTrue(media.open.call_args.args[0].full_url.endswith("/file"))
                response.close()

    def test_private_or_unrelated_video_renders_feedback(self):
        response, media = self.request_download("https://www.tiktok.com/@channel/video/123",
            {"id": "999", "video": {"downloadAddr": "https://v.tiktokcdn.com/other"}}, b"")
        self.assertContains(response, "no public MP4")
        media.open.assert_not_called()

    def test_html_response_is_never_saved_as_video(self):
        response, _ = self.request_download("https://www.facebook.com/watch/?v=123",
            {"id": "123", "playable_url": "https://s.fbcdn.net/file"}, b"<html>login</html>")
        self.assertContains(response, "no public MP4")

    def test_unrelated_hosts_do_not_make_requests(self):
        with patch("subscribers.video_download.build_opener") as opener:
            response = self.client.post(reverse("subscribers:video_download_tools"), {"video_url": "https://example.com/watch/?v=123"})
        self.assertContains(response, "Paste an HTTPS link")
        opener.assert_not_called()
        redirects = PlatformRedirects(lambda url: https_host(url) == "www.facebook.com")
        with self.assertRaises(VideoUnavailable):
            redirects.redirect_request(None, BytesIO(), 302, "", {}, "https://example.com/")
