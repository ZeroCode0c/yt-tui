"""Interactive workflows of the application."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum, auto
from pathlib import Path

from .config import MAX_ALLOWED_CONCURRENT_DOWNLOADS, SUPPORTED_BROWSERS
from .core.downloader import Downloader, DownloadRequest
from .core.formats import (
    DownloadMode,
    build_format_args,
    default_qualities,
    describe_download,
    probe_qualities,
)
from .core.session import Session
from .core.urls import UrlKind, classify_url, is_youtube_url
from .i18n import _, ngettext
from .ui.console import (
    ask,
    confirm,
    console,
    error,
    heading,
    info,
    pause,
    show_screen,
    success,
    warning,
)
from .ui.menu import select

URL_EXAMPLES = (
    "https://www.youtube.com/watch?v=VIDEO_ID",
    "https://youtu.be/VIDEO_ID",
    "https://www.youtube.com/shorts/VIDEO_ID",
    "https://www.youtube.com/playlist?list=PLAYLIST_ID",
)


class Action(Enum):
    BATCH = auto()
    PLAYLIST = auto()
    QUICK_AUDIO = auto()
    COOKIES = auto()
    CONCURRENCY = auto()
    HELP = auto()
    QUIT = auto()


@dataclass(frozen=True)
class FormatChoice:
    args: list[str]
    description: str


def url_kind_label(kind: UrlKind) -> str:
    labels = {
        UrlKind.VIDEO: _("Single video"),
        UrlKind.PLAYLIST_VIDEO: _("Video from a playlist (this video only)"),
        UrlKind.PLAYLIST: _("Whole playlist (all videos)"),
        UrlKind.UNKNOWN: _("Unknown type"),
    }
    return labels[kind]


# --------------------------------------------------------------------------
# Shared steps
# --------------------------------------------------------------------------


def collect_urls() -> list[str]:
    """Read YouTube URLs, one per line, until an empty line."""
    heading(_("Enter URLs"))
    info(_("Paste one YouTube URL per line and press Enter on an empty line to finish."))
    info(_("Supported URLs:"))
    for example in URL_EXAMPLES:
        info(f"  • {example}")
    console.print()

    urls: list[str] = []
    while True:
        url = ask(_("URL {number}: ").format(number=len(urls) + 1))
        if not url:
            break
        if not url.startswith(("http://", "https://")):
            warning(_("The URL must start with http:// or https://"))
        elif not is_youtube_url(url):
            warning(_("Only YouTube URLs are supported."))
        else:
            urls.append(url)

    if not urls:
        warning(_("No URLs were entered."))
    return urls


def choose_format(probe_url: str | None, session: Session) -> FormatChoice | None:
    """Ask for the download mode, subtitle language and quality.

    When ``probe_url`` is given, the qualities actually available for that
    video are offered; otherwise generic qualities are used.
    """
    mode = select(
        _("What do you want to download?"),
        [
            (DownloadMode.VIDEO, "📹 " + _("Video")),
            (DownloadMode.AUDIO, "🎵 " + _("Audio only (MP3)")),
            (
                DownloadMode.VIDEO_EMBEDDED_SUBTITLES,
                "📝 " + _("Video with embedded subtitles"),
            ),
            (
                DownloadMode.VIDEO_SEPARATE_SUBTITLES,
                "📄 " + _("Video and separate subtitle files"),
            ),
            (DownloadMode.SUBTITLES_ONLY, "💬 " + _("Subtitles only")),
        ],
    )
    if mode is None:
        return None

    languages = None
    if mode.needs_subtitles:
        languages = select(
            _("Subtitle language"),
            [
                ("en", _("English")),
                ("es", _("Spanish")),
                ("en,es", _("English and Spanish")),
                ("all", _("All available languages")),
            ],
        )
        if languages is None:
            return None

    quality = None
    if mode.needs_video_quality:
        if probe_url:
            info(_("Checking available formats..."))
            qualities = probe_qualities(probe_url, session.cookies_args())
        else:
            qualities = default_qualities()
        quality = select(_("Select the quality"), [(q, q.label) for q in qualities])
        if quality is None:
            return None

    return FormatChoice(
        args=build_format_args(mode, quality, languages),
        description=describe_download(mode, quality, languages),
    )


def _candidate_directories() -> list[tuple[Path, str]]:
    home = Path.home()
    candidates = [
        (home / "Videos", _("Videos folder")),
        (home / "Music", _("Music folder")),
        (home / "Downloads", _("Downloads folder")),
    ]
    return [(path, f"{label} ({path})") for path, label in candidates] + [
        (Path.cwd(), _("Current directory ({path})").format(path=Path.cwd()))
    ]


def choose_output_dir() -> Path | None:
    """Ask where to save the downloads, creating the directory if needed."""
    custom = Path()  # sentinel value for "enter a custom path"
    options: list[tuple[Path, str]] = [
        *_candidate_directories(),
        (custom, "🗂️  " + _("Another location...")),
    ]
    choice = select(_("Where should the downloads be saved?"), options)
    if choice is None:
        return None

    if choice is custom:
        heading(_("Custom directory"))
        raw = ask(_("Directory path: "))
        if not raw:
            warning(_("No path entered."))
            return None
        choice = Path(raw).expanduser()
        if not choice.is_dir() and not confirm(_("The directory does not exist. Create it?")):
            return None

    try:
        choice.mkdir(parents=True, exist_ok=True)
    except OSError as exc:
        error(_("Could not create the directory {path}: {error}").format(path=choice, error=exc))
        return None
    return choice


def run_download(request: DownloadRequest, session: Session) -> None:
    show_screen()
    try:
        Downloader(session, console).run(request)
    except KeyboardInterrupt:
        warning(_("Download cancelled by the user."))


# --------------------------------------------------------------------------
# Main menu actions
# --------------------------------------------------------------------------


def batch_download(session: Session) -> None:
    show_screen(_("Download videos"))
    info(_("Download one or more videos and playlists at once."))
    info(_("Each URL is handled according to its type."))

    urls = collect_urls()
    if not urls:
        pause()
        return

    heading(
        ngettext("{count} URL collected", "{count} URLs collected", len(urls)).format(
            count=len(urls)
        )
    )
    kinds = [classify_url(url) for url in urls]
    for number, (url, kind) in enumerate(zip(urls, kinds, strict=True), 1):
        info(f"{number:3d}. {url_kind_label(kind)}")
        info(f"     {url}")

    if UrlKind.PLAYLIST in kinds:
        console.print()
        warning(_("Playlists may contain many videos."))
        info(_('Use "Download a playlist" from the main menu to select specific items.'))

    console.print()
    if not confirm(_("Continue?")):
        return

    single_video = len(urls) == 1 and kinds[0] is not UrlKind.PLAYLIST
    choice = choose_format(urls[0] if single_video else None, session)
    if choice is None:
        return

    output_dir = choose_output_dir()
    if output_dir is None:
        return

    run_download(DownloadRequest(urls, output_dir, choice.args, choice.description), session)
    pause()


def _choose_playlist_items() -> str | None:
    """Return a ``--playlist-items`` value, ``""`` for all items or ``None`` to cancel."""
    choice = select(
        _("Which part of the playlist should be downloaded?"),
        [
            ("all", "🎬 " + _("The whole playlist")),
            ("range", "🎯 " + _("Specific items")),
        ],
    )
    if choice != "range":
        return None if choice is None else ""

    heading(_("Playlist items"))
    info(_("Examples:"))
    info("  • 1-10     " + _("items 1 to 10"))
    info("  • 5,8,12   " + _("items 5, 8 and 12"))
    info("  • 1-5,10   " + _("items 1 to 5 and item 10"))
    info("  • 1:10:2   " + _("every second item from 1 to 10"))
    console.print()
    items = ask(_("Items: "))
    if not items:
        warning(_("No items entered; the whole playlist will be downloaded."))
    return items


def playlist_download(session: Session) -> None:
    show_screen(_("Download a playlist"))
    info(_("Download every video of a YouTube playlist, or only some of them."))
    info(_("Examples:"))
    info("  • https://www.youtube.com/playlist?list=PLAYLIST_ID")
    info("  • https://www.youtube.com/watch?v=VIDEO_ID&list=PLAYLIST_ID")
    console.print()

    url = ask(_("Playlist URL: "))
    if not url:
        return
    if not is_youtube_url(url):
        error(_("The URL does not belong to YouTube."))
        pause()
        return

    kind = classify_url(url)
    if kind is UrlKind.PLAYLIST_VIDEO:
        warning(_("This URL points to a video inside a playlist."))
        info(_("The whole playlist will be downloaded, not just this video."))
        if not confirm(_("Continue?")):
            return
    elif kind is not UrlKind.PLAYLIST:
        warning(_("This URL does not look like a playlist."))
        if not confirm(_("Try to download it as a playlist anyway?")):
            return

    choice = choose_format(None, session)
    if choice is None:
        return

    output_dir = choose_output_dir()
    if output_dir is None:
        return

    items = _choose_playlist_items()
    if items is None:
        return

    args, description = list(choice.args), choice.description
    if items:
        args += ["--playlist-items", items]
        description += " " + _("(items: {items})").format(items=items)

    request = DownloadRequest([url], output_dir, args, description, force_playlist=True)
    run_download(request, session)
    pause()


def quick_audio_download(session: Session) -> None:
    show_screen(_("Quick audio download (MP3)"))
    info(_("Download only the audio track as a high-quality MP3 file."))

    urls = collect_urls()
    if not urls:
        pause()
        return

    output_dir = choose_output_dir()
    if output_dir is None:
        return

    request = DownloadRequest(
        urls,
        output_dir,
        build_format_args(DownloadMode.AUDIO),
        describe_download(DownloadMode.AUDIO),
    )
    run_download(request, session)
    pause()


def configure_cookies(session: Session) -> None:
    show_screen(_("Browser cookies"))
    info(
        _(
            "Using the cookies of a browser where you are signed in to YouTube allows "
            "downloading age-restricted or members-only content and helps avoid "
            '"Sign in to confirm you\'re not a bot" errors.'
        )
    )
    console.print()
    info(_("Current setting: {value}").format(value=session.cookies_browser or _("disabled")))

    options: list[tuple[str, str]] = [(b, "🌐 " + b.capitalize()) for b in SUPPORTED_BROWSERS]
    options.append(("", "🚫 " + _("Disable cookies")))
    browser = select(_("Which browser should cookies be read from?"), options)
    if browser is None:
        return

    session.set_cookies_browser(browser or None)
    show_screen(_("Browser cookies"))
    if browser:
        success(_("Cookies will be read from {browser}.").format(browser=browser.capitalize()))
        info(_("If yt-dlp cannot read them, close the browser and try again."))
    else:
        success(_("Browser cookies disabled."))
    pause()


def configure_concurrency(session: Session) -> None:
    show_screen(_("Parallel downloads"))
    info(_("Several videos or playlists can be downloaded at the same time."))
    info(_("A high value may saturate your connection or trigger YouTube rate limits."))
    console.print()
    info(_("Current value: {value}").format(value=session.max_concurrent_downloads))

    options = [
        (
            n,
            ngettext("{count} download at a time", "{count} downloads at a time", n).format(
                count=n
            ),
        )
        for n in range(1, MAX_ALLOWED_CONCURRENT_DOWNLOADS + 1)
    ]
    value = select(_("How many downloads should run at the same time?"), options)
    if value is not None:
        session.set_max_concurrent_downloads(value)


def show_help() -> None:
    show_screen(_("Help"))

    heading(_("Supported URLs"))
    for example in URL_EXAMPLES:
        info(f"  • {example}")
    info("  • https://www.youtube.com/watch?v=VIDEO_ID&list=PLAYLIST_ID")

    heading(_("Formats"))
    for line in (
        _("Video in the best available quality or a specific resolution"),
        _("Audio only, as a high-quality MP3 file"),
        _("Video with embedded subtitles"),
        _("Video and separate subtitle files"),
        _("Subtitles only"),
    ):
        info(f"  • {line}")

    heading(_("Tips"))
    for line in (
        _("For large playlists, download a range of items."),
        _("Automatic subtitles are not available for every video."),
        _("Enable browser cookies if YouTube asks you to sign in."),
        _("Press Ctrl+C during a download to cancel it."),
    ):
        info(f"  • {line}")

    heading(_("Requirements"))
    info("  • " + _("FFmpeg, to merge video and audio streams and to convert audio to MP3"))
    info("  • " + _("Write permission in the destination directory"))
    pause()


# --------------------------------------------------------------------------
# Main loop
# --------------------------------------------------------------------------


def main_menu(session: Session) -> Action:
    cookies = session.cookies_browser
    options = [
        (Action.BATCH, "🎬 " + _("Download videos")),
        (Action.PLAYLIST, "📋 " + _("Download a playlist")),
        (Action.QUICK_AUDIO, "🎵 " + _("Quick audio download (MP3)")),
        (
            Action.COOKIES,
            "🍪 "
            + (
                _("Browser cookies: {browser}").format(browser=cookies.capitalize())
                if cookies
                else _("Browser cookies: disabled")
            ),
        ),
        (
            Action.CONCURRENCY,
            "🧵 " + _("Parallel downloads: {count}").format(count=session.max_concurrent_downloads),
        ),
        (Action.HELP, "ℹ️  " + _("Help")),
        (Action.QUIT, "🚪 " + _("Quit")),
    ]
    return select(_("What do you want to do?"), options, back=False) or Action.QUIT


def run(session: Session | None = None) -> None:
    """Run the interactive application until the user quits."""
    session = session or Session()
    handlers = {
        Action.BATCH: batch_download,
        Action.PLAYLIST: playlist_download,
        Action.QUICK_AUDIO: quick_audio_download,
        Action.COOKIES: configure_cookies,
        Action.CONCURRENCY: configure_concurrency,
        Action.HELP: lambda _session: show_help(),
    }
    while (action := main_menu(session)) is not Action.QUIT:
        try:
            handlers[action](session)
        except KeyboardInterrupt:
            console.print()
            warning(_("Operation cancelled."))
            pause()
