"""User preferences that apply to the current session."""

from __future__ import annotations

from dataclasses import dataclass

from ..config import (
    DEFAULT_MAX_CONCURRENT_DOWNLOADS,
    MAX_ALLOWED_CONCURRENT_DOWNLOADS,
    SUPPORTED_BROWSERS,
)


@dataclass
class Session:
    """Settings chosen by the user while the application is running."""

    cookies_browser: str | None = None
    max_concurrent_downloads: int = DEFAULT_MAX_CONCURRENT_DOWNLOADS

    def set_cookies_browser(self, browser: str | None) -> None:
        """Use the cookies of ``browser`` for yt-dlp, or disable cookies with ``None``."""
        if browser is not None and browser not in SUPPORTED_BROWSERS:
            raise ValueError(f"Unsupported browser: {browser}")
        self.cookies_browser = browser

    def set_max_concurrent_downloads(self, value: int) -> None:
        """Set the number of parallel downloads, clamped to the allowed range."""
        self.max_concurrent_downloads = max(1, min(value, MAX_ALLOWED_CONCURRENT_DOWNLOADS))

    def cookies_args(self) -> list[str]:
        """yt-dlp arguments that enable browser cookies, if configured."""
        if self.cookies_browser:
            return ["--cookies-from-browser", self.cookies_browser]
        return []
