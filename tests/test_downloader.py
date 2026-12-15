from pathlib import Path

from yt_tui.core.downloader import (
    DownloadRequest,
    build_command,
    format_duration,
    plan_jobs,
)
from yt_tui.core.session import Session

VIDEO = "https://www.youtube.com/watch?v=abc123"
PLAYLIST_VIDEO = "https://www.youtube.com/watch?v=abc123&list=PL1"
PLAYLIST = "https://www.youtube.com/playlist?list=PL1"


def _request(urls: list[str], force_playlist: bool = False) -> DownloadRequest:
    return DownloadRequest(urls, Path("/tmp/out"), ["-f", "best"], "test", force_playlist)


def test_plan_jobs_detects_playlists() -> None:
    jobs = plan_jobs([VIDEO, PLAYLIST_VIDEO, PLAYLIST])
    assert [job.is_playlist for job in jobs] == [False, False, True]
    assert jobs[2].label == "[3/3]"


def test_plan_jobs_forced_playlist_mode() -> None:
    assert plan_jobs([PLAYLIST_VIDEO], force_playlist=True)[0].is_playlist


def test_video_command_strips_playlist() -> None:
    request = _request([PLAYLIST_VIDEO])
    command = build_command(plan_jobs(request.urls)[0], request, Session())
    assert command[-1] == VIDEO
    assert "--no-playlist" in command
    assert "--cookies-from-browser" not in command


def test_playlist_command() -> None:
    request = _request([PLAYLIST])
    session = Session()
    session.set_cookies_browser("firefox")
    command = build_command(plan_jobs(request.urls)[0], request, session)
    assert command[-1] == PLAYLIST
    assert "--yes-playlist" in command
    assert command[command.index("--cookies-from-browser") + 1] == "firefox"
    assert command[command.index("--paths") + 1] == str(Path("/tmp/out"))


def test_format_duration() -> None:
    assert format_duration(59.6) == "0:01:00"
    assert format_duration(3725) == "1:02:05"
