# yt-tui

**English** · [Español](README.es.md)

[![ci](https://github.com/ZeroCode0c/yt-tui/actions/workflows/ci.yml/badge.svg)](https://github.com/ZeroCode0c/yt-tui/actions/workflows/ci.yml)
![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue)
![Linux · macOS · Windows](https://img.shields.io/badge/platform-linux%20%C2%B7%20macos%20%C2%B7%20windows-lightgrey)
[![MIT](https://img.shields.io/badge/license-MIT-green)](LICENSE)

An interactive terminal interface for [yt-dlp](https://github.com/yt-dlp/yt-dlp).
Download YouTube videos, whole playlists, MP3 audio and subtitles from keyboard-driven
menus, with a live progress bar for each download.

## Features

- **Batch downloads** — paste several video and playlist URLs at once; each one is
  handled according to its type.
- **Playlists** — download a whole playlist or only selected items (`1-10`, `5,8,12`,
  `1:10:2`, …).
- **Formats** — video in the best quality or a specific resolution, MP3 audio,
  embedded or separate subtitles, or subtitles only.
- **Parallel downloads** — up to 8 simultaneous downloads, each with its own progress bar.
- **Browser cookies** — reuse your browser session to download age-restricted or
  members-only content and avoid "confirm you're not a bot" errors.
- **Internationalized** — interface available in English and Spanish, following the
  system locale (GNU gettext).

## What it looks like

<table>
<tr>
<td width="50%"><img src="docs/img/en/menu.png" alt="yt-tui main menu"/></td>
<td width="50%"><img src="docs/img/en/urls.png" alt="Pasting URLs to download"/></td>
</tr>
<tr>
<td><b>Main menu.</b> Arrow keys and Enter; cookies and parallel downloads are toggled right here.</td>
<td><b>Batch input.</b> Paste one URL per line — videos, Shorts and playlists can be mixed.</td>
</tr>
</table>

<sub>Screenshots of the real program; regenerate them with <code>python3 docs/screenshots.py</code> (needs tmux and Chromium).</sub>

## Requirements

- Python 3.10 or newer
- [FFmpeg](https://ffmpeg.org/) on your `PATH`, to merge video and audio streams and
  convert audio to MP3
- Recommended: a JavaScript runtime such as [Deno](https://deno.com/), which yt-dlp
  uses to unlock every YouTube format (see the
  [yt-dlp wiki](https://github.com/yt-dlp/yt-dlp/wiki/EJS))

## Installation

With [pipx](https://pipx.pypa.io/) (recommended):

```sh
pipx install git+https://github.com/ZeroCode0c/yt-tui.git
```

Or from a local clone:

```sh
git clone https://github.com/ZeroCode0c/yt-tui.git
cd yt-tui
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install .
```

With Nix (flake; FFmpeg included): `nix run github:ZeroCode0c/yt-tui`, or add
`inputs.yt-tui.url = "github:ZeroCode0c/yt-tui"` and install
`yt-tui.packages.${system}.default`.

## Usage

```sh
yt-tui                # start the interactive interface
yt-tui --lang es      # force a language
yt-tui --version
```

You can also run it as a module: `python -m yt_tui`.

| Key            | Action                |
| -------------- | --------------------- |
| `↑` `↓` / `k` `j` | Move              |
| `Home` / `End` | First / last option   |
| `Enter`        | Select                |
| `Esc` / `q`    | Go back               |
| `Ctrl+C`       | Cancel the current operation or download |

### Supported URLs

```text
https://www.youtube.com/watch?v=VIDEO_ID
https://youtu.be/VIDEO_ID
https://www.youtube.com/shorts/VIDEO_ID
https://www.youtube.com/playlist?list=PLAYLIST_ID
https://www.youtube.com/watch?v=VIDEO_ID&list=PLAYLIST_ID
```

A video URL that belongs to a playlist downloads only that video, unless you use the
**Download a playlist** option.

## Language

The interface language is taken from the standard locale environment variables
(`LANGUAGE`, `LC_ALL`, `LC_MESSAGES`, `LANG`) and falls back to English. Override it
with `--lang`:

```sh
LANGUAGE=es yt-tui
yt-tui --lang en
```

Want to add a language? See [CONTRIBUTING.md](CONTRIBUTING.md#translations).

## Development

```sh
python -m venv .venv && source .venv/bin/activate
make install     # editable install with dev dependencies
make check       # ruff + pytest
```

Project layout:

```text
src/yt_tui/
├── cli.py            # command-line entry point
├── app.py            # interactive workflows
├── config.py         # constants
├── i18n.py           # gettext integration
├── core/             # download logic (no UI)
│   ├── downloader.py # parallel yt-dlp runner with progress bars
│   ├── formats.py    # download modes, qualities, yt-dlp arguments
│   ├── progress.py   # yt-dlp progress parser
│   ├── session.py    # runtime preferences
│   ├── urls.py       # URL classification
│   └── ytdlp.py      # subprocess helpers
├── ui/               # Textual menu and console helpers
└── locales/          # gettext catalogs (.pot, .po, .mo)
```

## Disclaimer

This tool is a front end for yt-dlp. Only download content you have the right to
download, and respect YouTube's Terms of Service and the copyright of content creators.

## License

[MIT](LICENSE)
