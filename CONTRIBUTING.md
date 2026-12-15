# Contributing

Thanks for your interest in improving yt-tui!

## Development setup

```sh
git clone https://github.com/ZeroCode0c/yt-tui.git
cd yt-tui
python -m venv .venv
source .venv/bin/activate
make install
```

Before opening a pull request, make sure everything passes:

```sh
make format   # auto-format with ruff
make check    # lint + tests
```

Guidelines:

- Keep download logic in `core/` free of any user-interface code.
- Add tests for new behavior in `tests/`.
- Write user-facing strings in English and wrap them for translation (see below).

## Translations

yt-tui uses [GNU gettext](https://www.gnu.org/software/gettext/) through Python's
`gettext` module, with [Babel](https://babel.pocoo.org/) as the tooling.

### Marking strings

```python
from yt_tui.i18n import _, ngettext

print(_("Download videos"))
print(_("Destination: {path}").format(path=path))  # named placeholders
print(ngettext("{count} file", "{count} files", n).format(count=n))
```

- Always use named `{placeholders}` and call `.format()` **after** `_()`.
- Translate at call time, never at module import time.
- Do not split a sentence across several `_()` calls.
- Add context for translators with a `# Translators:` comment on the line above.

### Updating catalogs

```sh
make i18n-update    # extract strings into locales/yt_tui.pot and merge into every .po
# edit src/yt_tui/locales/<lang>/LC_MESSAGES/yt_tui.po
make i18n-compile   # build the .mo files
```

Both `.po` and compiled `.mo` files are committed; the test suite fails if a catalog is
incomplete or its `.mo` file is out of date.

### Adding a language

```sh
make i18n-init LANG_CODE=fr
# translate src/yt_tui/locales/fr/LC_MESSAGES/yt_tui.po
make i18n-compile
```

Then add the corresponding `Natural Language :: …` classifier to `pyproject.toml`.
