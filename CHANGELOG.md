# Changelog

All notable changes to this project are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added

- `flake.nix`: Nix package (runs the tests, includes FFmpeg).

## [0.1.0] - 2026-12-15

### Added

- Interactive terminal interface built with Textual and Rich.
- Batch download of videos and playlists with parallel downloads and per-item
  progress bars.
- Playlist downloads with item ranges.
- Video (quality selection), MP3 audio, embedded/separate subtitles and
  subtitles-only modes.
- Browser cookie support through yt-dlp's `--cookies-from-browser`.
- Internationalization with GNU gettext; English and Spanish translations.
