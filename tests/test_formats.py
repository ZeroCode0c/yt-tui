import pytest

from yt_tui import i18n
from yt_tui.core.formats import (
    BEST_FORMAT,
    DownloadMode,
    Quality,
    build_format_args,
    default_qualities,
    describe_download,
    format_size,
    qualities_from_formats,
)


@pytest.fixture(autouse=True)
def english() -> None:
    i18n.setup("en")


def test_video_uses_selected_quality() -> None:
    quality = Quality("bestvideo[height<=720]+bestaudio", 720)
    assert build_format_args(DownloadMode.VIDEO, quality) == ["-f", quality.format_spec]


def test_video_defaults_to_best_format() -> None:
    assert build_format_args(DownloadMode.VIDEO) == ["-f", BEST_FORMAT]


def test_audio_extracts_mp3() -> None:
    args = build_format_args(DownloadMode.AUDIO)
    assert "--extract-audio" in args
    assert args[args.index("--audio-format") + 1] == "mp3"


def test_embedded_subtitles() -> None:
    args = build_format_args(DownloadMode.VIDEO_EMBEDDED_SUBTITLES, None, "es")
    assert "--embed-subs" in args
    assert args[args.index("--sub-langs") + 1] == "es"


def test_subtitles_only_skips_media() -> None:
    args = build_format_args(DownloadMode.SUBTITLES_ONLY, None, "en")
    assert "--skip-download" in args
    assert "-f" not in args


def test_qualities_from_formats_sorted_and_deduplicated() -> None:
    formats = [
        {"height": 360, "vcodec": "avc1", "filesize": 1000},
        {"height": 1080, "vcodec": "vp9", "filesize_approx": 5000},
        {"height": 360, "vcodec": "vp9", "filesize": 2000},
        {"height": None, "vcodec": "none"},
    ]
    qualities = qualities_from_formats(formats)
    assert [q.height for q in qualities] == [None, 1080, 360]
    assert qualities[2].size_bytes == 2000


def test_qualities_from_formats_without_video_uses_defaults() -> None:
    assert qualities_from_formats([{"vcodec": "none"}]) == default_qualities()


def test_quality_label() -> None:
    assert Quality("x", 720, 1536).label == "720p (~1.5 KB)"
    assert Quality(BEST_FORMAT).label == "Best available quality"


@pytest.mark.parametrize(
    ("size", "expected"),
    [(512, "512.0 B"), (2048, "2.0 KB"), (5 * 1024**3, "5.0 GB"), (3 * 1024**4, "3072.0 GB")],
)
def test_format_size(size: int, expected: str) -> None:
    assert format_size(size) == expected


def test_describe_download() -> None:
    assert describe_download(DownloadMode.SUBTITLES_ONLY, None, "es") == "Subtitles only (es)"
