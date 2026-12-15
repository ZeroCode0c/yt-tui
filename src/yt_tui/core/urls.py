"""Classification and normalization of YouTube URLs."""

from __future__ import annotations

from enum import Enum
from urllib.parse import parse_qs, urlencode, urlparse, urlunparse

YOUTUBE_HOSTS = frozenset(
    {
        "youtube.com",
        "www.youtube.com",
        "m.youtube.com",
        "music.youtube.com",
        "youtu.be",
    }
)

# Query parameters that tie a video URL to a playlist.
_PLAYLIST_PARAMS = frozenset({"list", "index", "start_radio", "pp"})

_VIDEO_PATH_PREFIXES = ("/shorts/", "/live/", "/embed/")


class UrlKind(Enum):
    """What a URL points to."""

    VIDEO = "video"
    PLAYLIST_VIDEO = "playlist_video"
    PLAYLIST = "playlist"
    UNKNOWN = "unknown"


def is_youtube_url(url: str) -> bool:
    """Return ``True`` if ``url`` is an HTTP(S) URL on a YouTube domain."""
    parsed = urlparse(url)
    return parsed.scheme in ("http", "https") and (parsed.hostname or "") in YOUTUBE_HOSTS


def classify_url(url: str) -> UrlKind:
    """Determine whether ``url`` is a single video, a playlist or a playlist video."""
    parsed = urlparse(url)
    host = (parsed.hostname or "").lower()
    if host not in YOUTUBE_HOSTS:
        return UrlKind.UNKNOWN

    params = parse_qs(parsed.query)
    has_list = "list" in params

    if parsed.path.startswith("/playlist"):
        return UrlKind.PLAYLIST

    if host == "youtu.be":
        has_video = bool(parsed.path.strip("/"))
    else:
        has_video = "v" in params or parsed.path.startswith(_VIDEO_PATH_PREFIXES)

    if has_video and has_list:
        return UrlKind.PLAYLIST_VIDEO
    if has_video:
        return UrlKind.VIDEO
    if has_list:
        return UrlKind.PLAYLIST
    return UrlKind.UNKNOWN


def strip_playlist_params(url: str) -> str:
    """Remove playlist-related query parameters so only the video is downloaded."""
    parsed = urlparse(url)
    params = parse_qs(parsed.query, keep_blank_values=True)
    kept = {key: value for key, value in params.items() if key not in _PLAYLIST_PARAMS}
    if len(kept) == len(params):
        return url
    return urlunparse(parsed._replace(query=urlencode(kept, doseq=True)))
