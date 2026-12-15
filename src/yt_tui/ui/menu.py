"""Keyboard-driven selection menu built with Textual."""

from __future__ import annotations

from collections.abc import Sequence
from typing import TypeVar

from rich.text import Text
from textual import events
from textual.app import App, ComposeResult
from textual.widgets import Static

from ..config import UI_COLORS
from ..i18n import _

T = TypeVar("T")

_BACK = object()


class MenuApp(App[int]):
    """Full-screen menu that returns the index of the chosen option."""

    CSS = f"""
    Screen {{
        background: {UI_COLORS["background"]};
    }}

    #menu {{
        background: {UI_COLORS["background"]};
        color: {UI_COLORS["primary"]};
        border: round {UI_COLORS["accent"]};
        padding: 1 3;
        height: auto;
        width: auto;
        margin: 1 2;
    }}
    """

    def __init__(self, title: str, labels: Sequence[str]) -> None:
        super().__init__()
        self._title = title
        self._labels = list(labels)
        self._index = 0

    def compose(self) -> ComposeResult:
        yield Static(self._render_menu(), id="menu")

    def _render_menu(self) -> Text:
        text = Text()
        text.append(f"❯ {self._title}\n\n", style=f"bold {UI_COLORS['accent']}")
        for i, label in enumerate(self._labels):
            if i == self._index:
                text.append("▶ ", style=f"bold {UI_COLORS['text']}")
                text.append(f"{label}\n", style=f"bold {UI_COLORS['text']}")
            else:
                text.append(f"  {label}\n")
        text.append(
            "\n" + _("↑/↓ Move • Enter Select • Esc Back"),
            style=f"dim {UI_COLORS['accent']}",
        )
        return text

    def _move(self, index: int) -> None:
        self._index = max(0, min(index, len(self._labels) - 1))
        self.query_one("#menu", Static).update(self._render_menu())

    def on_key(self, event: events.Key) -> None:
        if event.key in ("up", "k"):
            self._move(self._index - 1)
        elif event.key in ("down", "j"):
            self._move(self._index + 1)
        elif event.key == "home":
            self._move(0)
        elif event.key == "end":
            self._move(len(self._labels) - 1)
        elif event.key == "enter":
            self.exit(self._index)
        elif event.key in ("escape", "q"):
            self.exit(None)


def select(title: str, options: Sequence[tuple[T, str]], back: bool = True) -> T | None:
    """Show a menu and return the value of the chosen option.

    ``options`` is a sequence of ``(value, label)`` pairs. Returns ``None`` if
    the user cancels or picks the "Back" entry (added when ``back`` is true).
    """
    values: list[object] = [value for value, _label in options]
    labels = [label for _value, label in options]
    if back:
        values.append(_BACK)
        labels.append("🔙 " + _("Back"))

    index = MenuApp(title, labels).run()
    if index is None or values[index] is _BACK:
        return None
    return values[index]  # type: ignore[return-value]
