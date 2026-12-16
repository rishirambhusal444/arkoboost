"""Read a public post and return the MP4 offered for that video."""

import json
import re
import time
from html.parser import HTMLParser
from http.client import HTTPException
from http.cookiejar import CookieJar
from tempfile import TemporaryFile
from urllib.parse import parse_qs, urlsplit
from urllib.request import HTTPRedirectHandler, HTTPCookieProcessor, Request, build_opener

from django.core.cache import cache
from django.http import FileResponse
from django.shortcuts import render
from django.views.decorators.http import require_http_methods


PAGE_HOSTS = {
    "Facebook": {"facebook.com", "www.facebook.com", "m.facebook.com", "web.facebook.com", "fb.watch"},
    "TikTok": {"tiktok.com", "www.tiktok.com", "m.tiktok.com", "vm.tiktok.com", "vt.tiktok.com"},
}
MEDIA_DOMAINS = {
    "Facebook": ("fbcdn.net", "fbsbx.com"),
    "TikTok": ("tiktok.com", "tiktokcdn.com", "tiktokcdn-us.com", "tiktokcdn-eu.com", "tiktokv.com",
               "tiktokv.us", "tiktokcdn-us.net", "muscdn.com", "byteoversea.com"),
}
MAX_VIDEO_BYTES = 50 * 1024 * 1024
MAX_PAGE_BYTES = 6 * 1024 * 1024
UNAVAILABLE = "This post has no public MP4 available to download. Check the post link and its sharing settings."


class VideoUnavailable(ValueError):
    pass


def https_host(url):
    if not isinstance(url, str) or re.search(r"[\s\\\x00-\x1f\x7f]", url):
        return None
    try:
        parts = urlsplit(url)
        if parts.scheme == "https" and parts.netloc.lower() == parts.hostname:
            return parts.hostname
    except ValueError:
        pass
    return None


def post_id(url, platform):
    parts = urlsplit(url)
    if platform == "Facebook":
        if parts.path.rstrip("/") in {"/watch", "/video.php", "/video/video.php"}:
            value = parse_qs(parts.query).get("v", [""])[0]
            return value if re.fullmatch(r"[0-9]+", value) else None
        pattern = r"/(?:reels?|[^/]+/(?:videos|posts)(?:/[^/]+)?)/([0-9]+|pfbid[A-Za-z0-9]+)/?"
    else:
        pattern = r"/@[\w.]+/video/([0-9]+)/?"
    match = re.fullmatch(pattern, parts.path)
    return match.group(1) if match else None


def platform_for_post(url):
    host = https_host(url)
    for platform, hosts in PAGE_HOSTS.items():
        if host not in hosts:
            continue
        path = urlsplit(url).path
        if post_id(url, platform):
            return platform
        if host in {"fb.watch", "vm.tiktok.com", "vt.tiktok.com"}:
            short_path = r"/[A-Za-z0-9_-]+/?"
        elif platform == "Facebook":
            short_path = r"/share/[rv]/[A-Za-z0-9_-]+/?"
        else:
            short_path = r"/t/[A-Za-z0-9_-]+/?"
        if re.fullmatch(short_path, path):
            return platform
    raise VideoUnavailable("Paste an HTTPS link to a Facebook video, Reel or TikTok video.")


def media_host_allowed(url, platform):
    host = https_host(url)
    return host in PAGE_HOSTS[platform] or bool(host and any(
        host == domain or host.endswith("." + domain) for domain in MEDIA_DOMAINS[platform]
    ))


class PlatformRedirects(HTTPRedirectHandler):
    max_redirections = 4

    def __init__(self, allow):
        self.allow = allow

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if not self.allow(newurl):
            fp.close()
            raise VideoUnavailable(UNAVAILABLE)
        return super().redirect_request(req, fp, code, msg, headers, newurl)


class PostMetadata(HTMLParser):
    def __init__(self):
        super().__init__()
        self.meta = {}
        self.scripts = []
        self.read_json = False

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "meta" and attrs.get("content"):
            self.meta.setdefault(attrs.get("property"), attrs["content"])
        elif tag == "script":
            self.read_json = attrs.get("type") == "application/json" or attrs.get("id") in {
                "__UNIVERSAL_DATA_FOR_REHYDRATION__", "SIGI_STATE",
            }

    def handle_endtag(self, tag):
        if tag == "script":
            self.read_json = False

    def handle_data(self, data):
        if self.read_json:
            try:
                self.scripts.append(json.loads(data))
            except (ValueError, RecursionError):
                pass


def objects_in(value):
    pending = [value]
    while pending:
        node = pending.pop()
        if isinstance(node, dict):
            yield node
            pending.extend(node.values())
        elif isinstance(node, list):
            pending.extend(node)


def media_urls(page, platform, video_id):
    for node in objects_in(page.scripts):
        if not video_id or str(node.get("id") or node.get("videoId")) != video_id:
            continue
        if platform == "TikTok":
            video = node.get("video")
            if isinstance(video, dict):
                yield video.get("downloadAddr")
                if isinstance(video.get("download"), dict):
                    yield video["download"].get("url")
        else:
            fields = node.get("videoDeliveryLegacyFields") or node
            if isinstance(fields, dict):
                for key in ("browser_native_hd_url", "playable_url_quality_hd", "browser_native_sd_url", "playable_url"):
                    yield fields.get(key)
            for entry in objects_in(node.get("videoDeliveryResponseFragment")):
                yield entry.get("progressive_url")
    if platform == "Facebook":
        for key in ("og:video:secure_url", "og:video:url", "og:video"):
            yield page.meta.get(key)


def download_post(url, platform):
    cookies = CookieJar()
    pages = build_opener(PlatformRedirects(lambda u: https_host(u) in PAGE_HOSTS[platform]),
                         HTTPCookieProcessor(cookies))
    pages.addheaders = [("User-Agent", "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36")]
    with pages.open(url, timeout=8) as response:
        final_url = response.geturl()
        platform_for_post(final_url)
        html = response.read(MAX_PAGE_BYTES + 1)
    if len(html) > MAX_PAGE_BYTES:
        raise VideoUnavailable(UNAVAILABLE)
    page = PostMetadata()
    page.feed(html.decode("utf-8", errors="replace"))
    canonical = page.meta.get("og:url")
    video_id = post_id(url, platform) or post_id(final_url, platform)
    if not video_id and https_host(canonical) in PAGE_HOSTS[platform]:
        video_id = post_id(canonical, platform)
    source = next((u for u in media_urls(page, platform, video_id) if media_host_allowed(u, platform)), None)
    if not source:
        raise VideoUnavailable(UNAVAILABLE)

    media = build_opener(PlatformRedirects(lambda u: media_host_allowed(u, platform)), HTTPCookieProcessor(cookies))
    media.addheaders = pages.addheaders
    with media.open(Request(source, headers={"Referer": final_url}), timeout=8) as upstream:
        length = upstream.headers.get("Content-Length")
        expected = int(length) if length and length.isdecimal() else None
        if expected is not None and expected > MAX_VIDEO_BYTES:
            raise VideoUnavailable("This video exceeds the 50 MB download limit.")
        video_file = TemporaryFile()
        try:
            deadline = time.monotonic() + 35
            prefix = upstream.read(12)
            if prefix[4:8] != b"ftyp":
                raise VideoUnavailable(UNAVAILABLE)
            video_file.write(prefix)
            while chunk := upstream.read1(128 * 1024):
                if time.monotonic() > deadline:
                    raise VideoUnavailable("The video took too long to download. Try again later.")
                if video_file.tell() + len(chunk) > MAX_VIDEO_BYTES:
                    raise VideoUnavailable("This video exceeds the 50 MB download limit.")
                video_file.write(chunk)
            if expected is not None and video_file.tell() != expected:
                raise VideoUnavailable("The transfer stopped early. Please try again.")
            video_file.seek(0)
            return FileResponse(video_file, as_attachment=True, filename=f"{platform.lower()}-{video_id or 'video'}.mp4",
                                content_type="video/mp4")
        except BaseException:
            video_file.close()
            raise


@require_http_methods(["GET", "POST"])
def video_download_tools(request):
    context = {}
    if request.method == "POST":
        url = request.POST.get("video_url", "").strip()
        context["video_url"] = url[:2048]
        try:
            if len(url) > 2048:
                raise VideoUnavailable("The link is too long. Copy the video's share link.")
            platform = platform_for_post(url)
            client = request.user.pk if request.user.is_authenticated else request.META.get("REMOTE_ADDR")
            if not cache.add(f"video-download:{client}", True, timeout=8):
                raise VideoUnavailable("Please wait a few seconds before starting another download.")
            return download_post(url, platform)
        except VideoUnavailable as exc:
            context["error"] = str(exc)
        except (OSError, HTTPException, ValueError):
            context["error"] = "The platform could not provide this video. Check that it opens publicly and try again."
    return render(request, "subscribers/video_download.html", context)
