"""Download engine: runs yt-dlp processes in parallel with live progress bars."""

from __future__ import annotations

import subprocess
import threading
import time
from collections.abc import Callable, Sequence
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass
from pathlib import Path

from rich.console import Console
from rich.progress import (
    BarColumn,
    DownloadColumn,
    Progress,
    TaskProgressColumn,
    TextColumn,
    TimeRemainingColumn,
)

from ..config import YTDLP_COMMON_ARGS
from ..i18n import _, ngettext
from . import ytdlp
from .progress import ProgressUpdate, parse_progress_line
from .session import Session
from .urls import UrlKind, classify_url, strip_playlist_params

_MAX_DESCRIPTION_LENGTH = 45


@dataclass(frozen=True)
class DownloadRequest:
    """Everything needed to download a set of URLs."""

    urls: Sequence[str]
    output_dir: Path
    format_args: Sequence[str]
    description: str
    force_playlist: bool = False


@dataclass(frozen=True)
class DownloadJob:
    """A single download (one video or one whole playlist)."""

    url: str
    index: int
    total: int
    is_playlist: bool

    @property
    def label(self) -> str:
        return f"[{self.index}/{self.total}]"


@dataclass(frozen=True)
class DownloadSummary:
    """Outcome of a batch of downloads."""

    succeeded: int
    failed: int
    elapsed_seconds: float


def plan_jobs(urls: Sequence[str], force_playlist: bool = False) -> list[DownloadJob]:
    """Turn URLs into download jobs, deciding which ones are whole playlists."""
    jobs = []
    for index, url in enumerate(urls, 1):
        kind = classify_url(url)
        is_playlist = kind is UrlKind.PLAYLIST or (
            force_playlist and kind is UrlKind.PLAYLIST_VIDEO
        )
        jobs.append(DownloadJob(url=url, index=index, total=len(urls), is_playlist=is_playlist))
    return jobs


def build_command(job: DownloadJob, request: DownloadRequest, session: Session) -> list[str]:
    """Build the yt-dlp command line for ``job``."""
    command = [
        *ytdlp.YTDLP_COMMAND,
        "--paths",
        str(request.output_dir),
        *request.format_args,
        *YTDLP_COMMON_ARGS,
        *session.cookies_args(),
    ]
    url = job.url
    if job.is_playlist:
        command += ["--yes-playlist", "--ignore-errors"]
    elif classify_url(url) in (UrlKind.VIDEO, UrlKind.PLAYLIST_VIDEO):
        url = strip_playlist_params(url)
        command.append("--no-playlist")
    command.append(url)
    return command


def format_duration(seconds: float) -> str:
    """Format a duration as ``H:MM:SS``."""
    minutes, secs = divmod(round(seconds), 60)
    hours, minutes = divmod(minutes, 60)
    return f"{hours}:{minutes:02d}:{secs:02d}"


def _truncate(text: str, length: int = _MAX_DESCRIPTION_LENGTH) -> str:
    return text if len(text) <= length else text[: length - 1] + "…"


def _build_progress(console: Console) -> Progress:
    return Progress(
        TextColumn("[bold]{task.fields[label]}[/bold]"),
        TextColumn("{task.description}"),
        BarColumn(bar_width=25),
        TaskProgressColumn(),
        DownloadColumn(),
        TimeRemainingColumn(),
        console=console,
    )


class Downloader:
    """Runs download jobs concurrently and tracks their yt-dlp processes."""

    def __init__(self, session: Session, console: Console | None = None) -> None:
        self._session = session
        self._console = console or Console()
        self._processes: set[subprocess.Popen[str]] = set()
        self._lock = threading.Lock()
        self._cancelled = threading.Event()

    def run(self, request: DownloadRequest) -> DownloadSummary:
        """Download every URL in ``request`` and return a summary.

        Raises :class:`KeyboardInterrupt` after stopping all running processes
        if the user cancels with Ctrl+C.
        """
        jobs = plan_jobs(request.urls, request.force_playlist)
        workers = max(1, min(self._session.max_concurrent_downloads, len(jobs)))
        self._print_header(request, jobs, workers)

        succeeded = failed = 0
        start = time.monotonic()
        self._cancelled.clear()

        with _build_progress(self._console) as progress:
            executor = ThreadPoolExecutor(max_workers=workers)
            try:
                futures = [executor.submit(self._run_job, job, request, progress) for job in jobs]
                for future in as_completed(futures):
                    if future.result():
                        succeeded += 1
                    else:
                        failed += 1
            except KeyboardInterrupt:
                progress.console.print(_("Cancelling running downloads..."))
                self._cancel()
                executor.shutdown(wait=True, cancel_futures=True)
                raise
            executor.shutdown(wait=True)

        summary = DownloadSummary(succeeded, failed, time.monotonic() - start)
        self._print_summary(request, summary)
        return summary

    def _run_job(self, job: DownloadJob, request: DownloadRequest, progress: Progress) -> bool:
        if self._cancelled.is_set():
            return False

        command = build_command(job, request, self._session)
        if job.is_playlist:
            description = _truncate(_("Playlist: {url}").format(url=job.url))
        else:
            title = ytdlp.fetch_title(strip_playlist_params(job.url), self._session.cookies_args())
            description = _truncate(title or job.url)

        task_id = progress.add_task(description, total=None, label=job.label)

        def on_progress(update: ProgressUpdate) -> None:
            if update.status == "downloading":
                if update.total_bytes:
                    progress.update(
                        task_id,
                        total=update.total_bytes,
                        completed=update.downloaded_bytes,
                    )
                else:
                    progress.update(task_id, completed=update.downloaded_bytes)
            elif update.status == "finished" and update.total_bytes:
                progress.update(task_id, total=update.total_bytes, completed=update.total_bytes)

        def on_log(line: str) -> None:
            progress.console.print(f"{job.label} {line}", markup=False, highlight=False)

        success = self._run_process(command, on_progress, on_log)
        progress.update(task_id, description=f"{description} {'✅' if success else '❌'}")
        return success

    def _run_process(
        self,
        command: list[str],
        on_progress: Callable[[ProgressUpdate], None],
        on_log: Callable[[str], None],
    ) -> bool:
        try:
            process = subprocess.Popen(
                command,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                bufsize=1,
            )
        except OSError as error:
            on_log(_("Could not start yt-dlp: {error}").format(error=error))
            return False

        with self._lock:
            self._processes.add(process)
        try:
            assert process.stdout is not None
            for line in process.stdout:
                update = parse_progress_line(line)
                if update is not None:
                    on_progress(update)
                elif line.strip():
                    on_log(line.rstrip())
            process.wait()
        finally:
            with self._lock:
                self._processes.discard(process)

        return process.returncode == 0 and not self._cancelled.is_set()

    def _cancel(self) -> None:
        self._cancelled.set()
        with self._lock:
            for process in self._processes:
                process.terminate()

    def _print_header(
        self, request: DownloadRequest, jobs: list[DownloadJob], workers: int
    ) -> None:
        playlists = sum(job.is_playlist for job in jobs)
        print_ = self._console.print
        print_(f"[bold]{_('Starting downloads')}[/bold]")
        print_(_("Items: {count}").format(count=len(jobs)))
        print_(_("Playlists: {count}").format(count=playlists))
        print_(_("Single videos: {count}").format(count=len(jobs) - playlists))
        print_(_("Parallel downloads: {count}").format(count=workers))
        print_(_("Destination: {path}").format(path=request.output_dir), markup=False)
        print_(_("Format: {format}").format(format=request.description), markup=False)
        self._console.rule()

    def _print_summary(self, request: DownloadRequest, summary: DownloadSummary) -> None:
        self._console.rule()
        self._console.print(f"[bold]{_('Summary')}[/bold]")
        self._console.print(
            "✅ "
            + ngettext(
                "{count} download succeeded",
                "{count} downloads succeeded",
                summary.succeeded,
            ).format(count=summary.succeeded)
        )
        if summary.failed:
            self._console.print(
                "❌ "
                + ngettext(
                    "{count} download failed",
                    "{count} downloads failed",
                    summary.failed,
                ).format(count=summary.failed)
            )
        self._console.print(
            _("Total time: {duration}").format(duration=format_duration(summary.elapsed_seconds))
        )
        self._console.print(
            _("Files saved to: {path}").format(path=request.output_dir), markup=False
        )
