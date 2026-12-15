import pytest

from yt_tui.config import MAX_ALLOWED_CONCURRENT_DOWNLOADS
from yt_tui.core.session import Session


def test_concurrency_is_clamped() -> None:
    session = Session()
    session.set_max_concurrent_downloads(0)
    assert session.max_concurrent_downloads == 1
    session.set_max_concurrent_downloads(1000)
    assert session.max_concurrent_downloads == MAX_ALLOWED_CONCURRENT_DOWNLOADS


def test_cookies_args() -> None:
    session = Session()
    assert session.cookies_args() == []
    session.set_cookies_browser("chrome")
    assert session.cookies_args() == ["--cookies-from-browser", "chrome"]
    session.set_cookies_browser(None)
    assert session.cookies_args() == []


def test_rejects_unknown_browser() -> None:
    with pytest.raises(ValueError):
        Session().set_cookies_browser("netscape")
