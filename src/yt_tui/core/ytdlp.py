"""Thin helpers to invoke yt-dlp as a subprocess."""

from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
from typing import Any

from ..config import METADATA_TIMEOUT_SECONDS

# Run yt-dlp with the same interpreter as the application, so it works even
# when the ``yt-dlp`` executable is not on PATH (e.g. when installed with pipx).
YTDLP_COMMAND: tuple[str, ...] = (sys.executable, "-m", "yt_dlp")


def is_available() -> bool:
    """Return ``True`` if the yt-dlp package can be imported."""
    return importlib.util.find_spec("yt_dlp") is not None


def _run_metadata_query(args: list[str]) -> str | None:
    try:
        result = subprocess.run(
            [*YTDLP_COMMAND, "--no-warnings", *args],
            capture_output=True,
            text=True,
            timeout=METADATA_TIMEOUT_SECONDS,
            check=False,
        )
    except (OSError, subprocess.TimeoutExpired):
        return None
    if result.returncode != 0:
        return None
    return result.stdout.strip() or None


def fetch_title(url: str, extra_args: list[str]) -> str | None:
    """Return the title of the video at ``url``, or ``None`` if unavailable."""
    output = _run_metadata_query(["--print", "title", "--no-playlist", *extra_args, url])
    return output.splitlines()[0] if output else None


def fetch_info(url: str, extra_args: list[str]) -> dict[str, Any] | None:
    """Return yt-dlp's JSON metadata for the video at ``url``."""
    output = _run_metadata_query(["--dump-single-json", "--no-playlist", *extra_args, url])
    if not output:
        return None
    try:
        return json.loads(output)
    except json.JSONDecodeError:
        return None
