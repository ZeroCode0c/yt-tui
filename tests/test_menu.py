import asyncio

from yt_tui.ui.menu import MenuApp


def _choose(keys: list[str]) -> int | None:
    async def scenario() -> int | None:
        app = MenuApp("Title", ["first", "second", "third"])
        async with app.run_test() as pilot:
            await pilot.press(*keys)
        return app.return_value

    return asyncio.run(scenario())


def test_enter_selects_current_option() -> None:
    assert _choose(["enter"]) == 0


def test_arrow_keys_move_and_clamp() -> None:
    assert _choose(["down", "down", "down", "enter"]) == 2
    assert _choose(["down", "up", "up", "enter"]) == 0


def test_escape_cancels() -> None:
    assert _choose(["escape"]) is None
