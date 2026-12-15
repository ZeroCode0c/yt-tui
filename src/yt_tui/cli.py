"""Command-line entry point."""

from __future__ import annotations

import argparse
import sys
from collections.abc import Sequence

from . import __version__, i18n
from .config import APP_NAME
from .core import ytdlp
from .i18n import _


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog=APP_NAME,
        description=_(
            "Interactive terminal interface for downloading YouTube videos, "
            "playlists, audio and subtitles with yt-dlp."
        ),
    )
    parser.add_argument(
        "--lang",
        metavar="CODE",
        help=_("interface language (e.g. en, es); defaults to the system locale"),
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    # Resolve --lang first so that the help text itself is translated.
    pre_parser = argparse.ArgumentParser(add_help=False)
    pre_parser.add_argument("--lang")
    language = pre_parser.parse_known_args(argv)[0].lang
    if language:
        i18n.setup(language)

    build_parser().parse_args(argv)

    if not ytdlp.is_available():
        print(
            _("Error: yt-dlp is not installed. Install it with: pip install yt-dlp"),
            file=sys.stderr,
        )
        return 1

    from .app import run
    from .ui.console import clear_screen

    try:
        run()
    except KeyboardInterrupt:
        return 130
    clear_screen()
    return 0
