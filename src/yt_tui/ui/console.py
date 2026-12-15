"""Plain console helpers: screen clearing, headings and prompts."""

from __future__ import annotations

import os
import unicodedata

from rich.console import Console
from rich.panel import Panel

from ..config import APP_NAME, UI_COLORS
from ..i18n import _

console = Console(highlight=False)


def clear_screen() -> None:
    """Clear the terminal."""
    os.system("cls" if os.name == "nt" else "clear")


def show_screen(title: str | None = None) -> None:
    """Clear the terminal and show the application banner and an optional heading."""
    clear_screen()
    console.print(
        Panel.fit(f"[bold]{APP_NAME}[/bold]", border_style=UI_COLORS["accent"], padding=(0, 4))
    )
    if title:
        heading(title)


def heading(title: str) -> None:
    """Print a section heading."""
    console.print()
    console.print(f"[bold {UI_COLORS['accent']}]{title}[/]")
    console.rule(style="dim")


def info(message: str) -> None:
    console.print(message, markup=False)


def success(message: str) -> None:
    console.print(f"✅ {message}", markup=False)


def warning(message: str) -> None:
    console.print(f"⚠️  {message}", markup=False)


def error(message: str) -> None:
    console.print(f"❌ {message}", markup=False)


def _normalize(answer: str) -> str:
    decomposed = unicodedata.normalize("NFKD", answer.strip().lower())
    return "".join(char for char in decomposed if not unicodedata.combining(char))


def confirm(question: str) -> bool:
    """Ask a yes/no question; the default answer is "no"."""
    # Translators: short and long forms of "yes" accepted in yes/no prompts.
    accepted = {_normalize(word) for word in ("y", "yes", _("y"), _("yes"))}
    # Translators: hint shown after a yes/no question; the default is "no".
    answer = ask(f"{question} {_('[y/N]')} ")
    return _normalize(answer) in accepted


def ask(prompt: str) -> str:
    """Read a line of input; returns an empty string on end of input."""
    try:
        return input(prompt).strip()
    except EOFError:
        return ""


def pause() -> None:
    """Wait until the user presses Enter."""
    ask("\n" + _("Press Enter to continue..."))
