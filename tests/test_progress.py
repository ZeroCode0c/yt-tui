from yt_tui.config import YTDLP_PROGRESS_MARKER
from yt_tui.core.progress import ProgressUpdate, parse_progress_line


def test_parses_progress_line() -> None:
    line = f"{YTDLP_PROGRESS_MARKER}|downloading|1024|4096|NA\n"
    assert parse_progress_line(line) == ProgressUpdate("downloading", 1024, 4096)


def test_falls_back_to_estimated_total() -> None:
    line = f"{YTDLP_PROGRESS_MARKER}|downloading|512.0|NA|2048.7"
    assert parse_progress_line(line) == ProgressUpdate("downloading", 512, 2048)


def test_unknown_values_are_none() -> None:
    line = f"{YTDLP_PROGRESS_MARKER}|downloading|NA|NA|NA"
    assert parse_progress_line(line) == ProgressUpdate("downloading", None, None)


def test_regular_log_line_is_ignored() -> None:
    assert parse_progress_line("[youtube] abc123: Downloading webpage") is None


def test_malformed_progress_line_is_ignored() -> None:
    assert parse_progress_line(f"{YTDLP_PROGRESS_MARKER}|downloading") is None
