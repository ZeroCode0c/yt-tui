"""Application-wide constants."""

from __future__ import annotations

APP_NAME = "yt-tui"

UI_COLORS = {
    "background": "#0A192F",
    "primary": "#64FFDA",
    "accent": "#1DE9B6",
    "text": "#FFFFFF",
}

# Concurrency limits for batch downloads.
DEFAULT_MAX_CONCURRENT_DOWNLOADS = 3
MAX_ALLOWED_CONCURRENT_DOWNLOADS = 8

# Timeout for lightweight metadata queries (titles, available formats).
METADATA_TIMEOUT_SECONDS = 30

# Browsers supported by yt-dlp's ``--cookies-from-browser`` option.
SUPPORTED_BROWSERS = (
    "firefox",
    "chrome",
    "chromium",
    "brave",
    "edge",
    "opera",
    "vivaldi",
    "safari",
)

# Unique marker that prefixes every progress line emitted by yt-dlp so that
# progress updates can be told apart from regular log output.
YTDLP_PROGRESS_MARKER = "@@YTTUI_PROGRESS@@"

# Ask yt-dlp for raw numeric fields (instead of preformatted strings such as
# "45.2%") separated by "|", so they can be parsed reliably.
YTDLP_PROGRESS_TEMPLATE = (
    f"download:{YTDLP_PROGRESS_MARKER}|%(progress.status)s|%(progress.downloaded_bytes)s|"
    "%(progress.total_bytes)s|%(progress.total_bytes_estimate)s"
)

YTDLP_COMMON_ARGS = (
    "--no-overwrites",
    "--newline",
    "--concurrent-fragments",
    "4",
    "--progress-template",
    YTDLP_PROGRESS_TEMPLATE,
)
