import pytest

from yt_tui.core.urls import UrlKind, classify_url, is_youtube_url, strip_playlist_params


@pytest.mark.parametrize(
    ("url", "kind"),
    [
        ("https://www.youtube.com/watch?v=abc123", UrlKind.VIDEO),
        ("https://youtu.be/abc123", UrlKind.VIDEO),
        ("https://www.youtube.com/shorts/abc123", UrlKind.VIDEO),
        ("https://m.youtube.com/watch?v=abc123&t=42", UrlKind.VIDEO),
        ("https://www.youtube.com/watch?v=abc123&list=PL1", UrlKind.PLAYLIST_VIDEO),
        ("https://youtu.be/abc123?list=PL1", UrlKind.PLAYLIST_VIDEO),
        ("https://www.youtube.com/playlist?list=PL1", UrlKind.PLAYLIST),
        ("https://music.youtube.com/playlist?list=PL1", UrlKind.PLAYLIST),
        ("https://www.youtube.com/@channel/videos", UrlKind.UNKNOWN),
        ("https://example.com/watch?v=abc123", UrlKind.UNKNOWN),
    ],
)
def test_classify_url(url: str, kind: UrlKind) -> None:
    assert classify_url(url) is kind


@pytest.mark.parametrize(
    ("url", "expected"),
    [
        ("https://www.youtube.com/watch?v=abc123", True),
        ("http://youtu.be/abc123", True),
        ("https://youtube.com.evil.example/watch?v=abc123", False),
        ("ftp://www.youtube.com/watch?v=abc123", False),
        ("not a url", False),
    ],
)
def test_is_youtube_url(url: str, expected: bool) -> None:
    assert is_youtube_url(url) is expected


def test_strip_playlist_params_keeps_video_and_timestamp() -> None:
    url = "https://www.youtube.com/watch?v=abc123&list=PL1&index=4&t=42"
    assert strip_playlist_params(url) == "https://www.youtube.com/watch?v=abc123&t=42"


def test_strip_playlist_params_short_url() -> None:
    assert strip_playlist_params("https://youtu.be/abc123?list=PL1") == "https://youtu.be/abc123"


def test_strip_playlist_params_returns_unchanged_url() -> None:
    url = "https://www.youtube.com/watch?v=abc123"
    assert strip_playlist_params(url) == url
