"""Internationalization (i18n) based on GNU gettext.

Source strings are written in English and wrapped in :func:`_` (or
:func:`ngettext` for plurals). Compiled catalogs live in
``locales/<language>/LC_MESSAGES/yt_tui.mo``.

The language is resolved from the standard environment variables
(``LANGUAGE``, ``LC_ALL``, ``LC_MESSAGES`` and ``LANG``) or set explicitly
with :func:`setup`. When no catalog matches, the English source strings are
used.

Strings must be translated at call time, never at import time, so that a
language selected with :func:`setup` takes effect everywhere. Use :func:`N_`
to mark module-level constants for extraction and translate them later.
"""

from __future__ import annotations

import gettext
from pathlib import Path

DOMAIN = "yt_tui"
LOCALE_DIR = Path(__file__).resolve().parent / "locales"

_translation: gettext.NullTranslations = gettext.NullTranslations()


def setup(language: str | None = None) -> None:
    """Load the message catalog for ``language`` (or the environment's locale)."""
    global _translation
    languages = [language] if language else None
    _translation = gettext.translation(
        DOMAIN, localedir=LOCALE_DIR, languages=languages, fallback=True
    )


def _(message: str) -> str:
    """Translate ``message`` into the active language."""
    return _translation.gettext(message)


def ngettext(singular: str, plural: str, n: int) -> str:
    """Translate a message with plural forms according to ``n``."""
    return _translation.ngettext(singular, plural, n)


def N_(message: str) -> str:  # noqa: N802 - conventional gettext name
    """Mark ``message`` for extraction without translating it."""
    return message


setup()
