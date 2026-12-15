"""Download modes, quality choices and the yt-dlp arguments they map to."""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from enum import Enum
from typing import Any

from ..i18n import _
from . import ytdlp
from .urls import strip_playlist_params

BEST_FORMAT = "bestvideo*+bestaudio/best"
DEFAULT_HEIGHTS = (1080, 720, 480, 360)


class DownloadMode(Enum):
    """What the user wants to obtain from a URL."""

    VIDEO = "video"
    AUDIO = "audio"
    VIDEO_EMBEDDED_SUBTITLES = "video_embedded_subtitles"
    VIDEO_SEPARATE_SUBTITLES = "video_separate_subtitles"
    SUBTITLES_ONLY = "subtitles_only"

    @property
    def needs_video_quality(self) -> bool:
        return self in (
            DownloadMode.VIDEO,
            DownloadMode.VIDEO_EMBEDDED_SUBTITLES,
            DownloadMode.VIDEO_SEPARATE_SUBTITLES,
        )

    @property
    def needs_subtitles(self) -> bool:
        return self in (
            DownloadMode.VIDEO_EMBEDDED_SUBTITLES,
            DownloadMode.VIDEO_SEPARATE_SUBTITLES,
            DownloadMode.SUBTITLES_ONLY,
        )


@dataclass(frozen=True)
class Quality:
    """A selectable video quality."""

    format_spec: str
    height: int | None = None
    size_bytes: int | None = None

    @property
    def label(self) -> str:
        if self.height is None:
            return _("Best available quality")
        label = f"{self.height}p"
        if self.size_bytes:
            label += f" (~{format_size(self.size_bytes)})"
        return label


def format_size(size_bytes: float) -> str:
    """Format a byte count as a human-readable size (e.g. ``1.5 GB``)."""
    for unit in ("B", "KB", "MB", "GB"):
        if size_bytes < 1024 or unit == "GB":
            break
        size_bytes /= 1024
    return f"{size_bytes:.1f} {unit}"


def _height_format(height: int) -> str:
    return f"bestvideo[height<={height}]+bestaudio/best[height<={height}]"


def default_qualities() -> list[Quality]:
    """Generic qualities that apply to any video (used for batches and playlists)."""
    return [Quality(BEST_FORMAT)] + [Quality(_height_format(h), h) for h in DEFAULT_HEIGHTS]


def qualities_from_formats(formats: Iterable[Mapping[str, Any]]) -> list[Quality]:
    """Build the quality list from yt-dlp's ``formats`` metadata."""
    sizes: dict[int, int | None] = {}
    for fmt in formats:
        height = fmt.get("height")
        if not height or fmt.get("vcodec") == "none":
            continue
        size = fmt.get("filesize") or fmt.get("filesize_approx")
        previous = sizes.get(height)
        sizes[height] = max(filter(None, (previous, size)), default=None)

    if not sizes:
        return default_qualities()

    return [Quality(BEST_FORMAT)] + [
        Quality(_height_format(height), height, sizes[height])
        for height in sorted(sizes, reverse=True)
    ]


def probe_qualities(url: str, extra_args: list[str]) -> list[Quality]:
    """Query the qualities actually available for a single video."""
    info = ytdlp.fetch_info(strip_playlist_params(url), extra_args)
    if not info:
        return default_qualities()
    return qualities_from_formats(info.get("formats") or [])


def build_format_args(
    mode: DownloadMode,
    quality: Quality | None = None,
    subtitle_languages: str | None = None,
) -> list[str]:
    """Translate the user's choices into yt-dlp command-line arguments."""
    format_spec = quality.format_spec if quality else BEST_FORMAT

    if mode is DownloadMode.AUDIO:
        return [
            "-f",
            "bestaudio/best",
            "--extract-audio",
            "--audio-format",
            "mp3",
            "--audio-quality",
            "0",
        ]

    if mode is DownloadMode.VIDEO:
        return ["-f", format_spec]

    args = [
        "--write-subs",
        "--write-auto-subs",
        "--sub-langs",
        subtitle_languages or "en",
    ]
    if mode is DownloadMode.VIDEO_EMBEDDED_SUBTITLES:
        args += ["--embed-subs", "-f", format_spec]
    elif mode is DownloadMode.VIDEO_SEPARATE_SUBTITLES:
        args += ["-f", format_spec]
    else:
        args.append("--skip-download")
    return args


def describe_download(
    mode: DownloadMode,
    quality: Quality | None = None,
    subtitle_languages: str | None = None,
) -> str:
    """Human-readable, translated summary of the chosen format."""
    quality_label = quality.label if quality else _("Best available quality")
    languages = subtitle_languages or "en"

    if mode is DownloadMode.AUDIO:
        return _("Audio only (MP3)")
    if mode is DownloadMode.VIDEO:
        return _("Video, {quality}").format(quality=quality_label)
    if mode is DownloadMode.VIDEO_EMBEDDED_SUBTITLES:
        return _("Video, {quality}, embedded subtitles ({languages})").format(
            quality=quality_label, languages=languages
        )
    if mode is DownloadMode.VIDEO_SEPARATE_SUBTITLES:
        return _("Video, {quality}, separate subtitles ({languages})").format(
            quality=quality_label, languages=languages
        )
    return _("Subtitles only ({languages})").format(languages=languages)
