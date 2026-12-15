"""Checks that the message catalogs are complete and compiled."""

from pathlib import Path

import pytest
from babel.messages.mofile import read_mo
from babel.messages.pofile import read_po

from yt_tui import i18n

LOCALES = Path(i18n.LOCALE_DIR)
TEMPLATE = LOCALES / f"{i18n.DOMAIN}.pot"
CATALOGS = sorted(LOCALES.glob(f"*/LC_MESSAGES/{i18n.DOMAIN}.po"))


def _key(value: object) -> object:
    return tuple(value) if isinstance(value, (list, tuple)) else value


def _ids(path: Path) -> set:
    with path.open("rb") as f:
        return {_key(message.id) for message in read_po(f) if message.id}


def test_at_least_one_translation_exists() -> None:
    assert CATALOGS


@pytest.mark.parametrize("po_path", CATALOGS, ids=lambda p: p.parent.parent.name)
def test_catalog_is_complete(po_path: Path) -> None:
    with po_path.open("rb") as f:
        catalog = read_po(f)
    assert _ids(po_path) == _ids(TEMPLATE), "run `make i18n-update`"
    for message in catalog:
        if not message.id:
            continue
        assert not message.fuzzy, message.id
        strings = message.string if isinstance(message.string, tuple) else (message.string,)
        assert all(strings), f"untranslated: {message.id!r}"


@pytest.mark.parametrize("po_path", CATALOGS, ids=lambda p: p.parent.parent.name)
def test_compiled_catalog_is_up_to_date(po_path: Path) -> None:
    with po_path.open("rb") as f:
        po = {_key(m.id): _key(m.string) for m in read_po(f) if m.id}
    with po_path.with_suffix(".mo").open("rb") as f:
        mo = {_key(m.id): _key(m.string) for m in read_mo(f) if m.id}
    assert po == mo, "run `make i18n-compile`"


def test_spanish_translation_is_loaded() -> None:
    try:
        i18n.setup("es")
        assert i18n._("Quit") == "Salir"
        assert i18n.ngettext("{count} URL collected", "{count} URLs collected", 2) == (
            "{count} URLs recopiladas"
        )
        i18n.setup("en")
        assert i18n._("Quit") == "Quit"
    finally:
        i18n.setup()


def test_unknown_language_falls_back_to_english() -> None:
    try:
        i18n.setup("xx")
        assert i18n._("Quit") == "Quit"
    finally:
        i18n.setup()
