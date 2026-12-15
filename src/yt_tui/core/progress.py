"""Parsing of the progress lines emitted by yt-dlp.

See ``YTDLP_PROGRESS_TEMPLATE`` in :mod:`yt_tui.config`.
"""

from __future__ import annotations

from dataclasses import dataclass

from ..config import YTDLP_PROGRESS_MARKER


@dataclass(frozen=True)
class ProgressUpdate:
    """A progress update for an ongoing download."""

    status: str
    downloaded_bytes: int | None
    total_bytes: int | None


def _parse_number(value: str) -> int | None:
    value = value.strip()
    if not value or value == "NA":
        return None
    try:
        return int(float(value))
    except ValueError:
        return None


def parse_progress_line(line: str) -> ProgressUpdate | None:
    """Parse a line of yt-dlp output.

    Returns a :class:`ProgressUpdate` if the line carries the progress marker,
    or ``None`` if it is a regular log line.
    """
    marker_pos = line.find(YTDLP_PROGRESS_MARKER)
    if marker_pos == -1:
        return None

    parts = line[marker_pos + len(YTDLP_PROGRESS_MARKER) :].strip().lstrip("|").split("|")
    if len(parts) < 4:
        return None

    status, downloaded, total, total_estimate = parts[:4]
    total_bytes = _parse_number(total)
    if total_bytes is None:
        total_bytes = _parse_number(total_estimate)

    return ProgressUpdate(
        status=status.strip(),
        downloaded_bytes=_parse_number(downloaded),
        total_bytes=total_bytes,
    )
