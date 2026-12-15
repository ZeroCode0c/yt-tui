PYTHON  ?= python3
DOMAIN  := yt_tui
LOCALES := src/yt_tui/locales
POT     := $(LOCALES)/$(DOMAIN).pot
VERSION := $(shell sed -n 's/^__version__ = "\(.*\)"/\1/p' src/yt_tui/__init__.py)

.PHONY: help install lint format test i18n-extract i18n-update i18n-compile i18n-init check

help:
	@echo "install        Install the package in editable mode with dev dependencies"
	@echo "lint           Run ruff (lint + format check)"
	@echo "format         Format the code with ruff"
	@echo "test           Run the test suite"
	@echo "i18n-extract   Extract translatable strings into $(POT)"
	@echo "i18n-update    Merge $(POT) into every .po catalog"
	@echo "i18n-compile   Compile .po catalogs into .mo files"
	@echo "i18n-init      Start a new catalog: make i18n-init LANG_CODE=fr"
	@echo "check          lint + test"

install:
	$(PYTHON) -m pip install -e ".[dev]"

lint:
	$(PYTHON) -m ruff check .
	$(PYTHON) -m ruff format --check .

format:
	$(PYTHON) -m ruff format .
	$(PYTHON) -m ruff check --fix .

test:
	$(PYTHON) -m pytest

i18n-extract:
	$(PYTHON) -m babel.messages.frontend extract \
		--project=yt-tui --version=$(VERSION) --copyright-holder="ZeroCode0c" \
		--msgid-bugs-address=https://github.com/ZeroCode0c/yt-tui/issues --add-comments=Translators: \
		--sort-by-file --width=100 -o $(POT) src/yt_tui

i18n-update: i18n-extract
	$(PYTHON) -m babel.messages.frontend update -i $(POT) -d $(LOCALES) -D $(DOMAIN) --width=100

i18n-compile:
	$(PYTHON) -m babel.messages.frontend compile -d $(LOCALES) -D $(DOMAIN) --statistics

i18n-init:
	@test -n "$(LANG_CODE)" || (echo "Usage: make i18n-init LANG_CODE=<code>" && exit 1)
	$(PYTHON) -m babel.messages.frontend init -i $(POT) -d $(LOCALES) -D $(DOMAIN) -l $(LANG_CODE) --width=100

check: lint test
