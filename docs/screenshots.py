#!/usr/bin/env python3
"""Regenerates the README screenshots (docs/img/<lang>/*.png).

    python3 docs/screenshots.py          # every language in src/yt_tui/locales/
    python3 docs/screenshots.py es       # just one

Runs the real yt-tui (from .venv, or the yt-tui on PATH) inside a detached tmux
session with a temporary HOME, drives the menus with key presses, captures the
pane with its colors (tmux capture-pane -e), turns the ANSI into HTML and
photographs it with headless Chromium. Nothing is downloaded.

Needs: tmux and chromium (or google-chrome).
"""

import html
import os
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
COLS, ROWS = 96, 24
SOCK = "yt-tui-shots"
LOCALES = {"en": "en_US.UTF-8", "es": "es_ES.UTF-8"}


def tmux(*args, check=True):
    return subprocess.run(["tmux", "-L", SOCK, *args], check=check, capture_output=True, text=True)


def capture():
    return tmux("capture-pane", "-e", "-p").stdout.removesuffix("\n")


def keys(*ks, pause=0.6):
    for k in ks:
        tmux("send-keys", k)
        time.sleep(pause)


BASIC = ["#15161e", "#f7768e", "#9ece6a", "#e0af68", "#7aa2f7", "#bb9af7", "#7dcfff", "#a9b1d6"]
BRIGHT = ["#414868", "#ff899d", "#9fe044", "#faba4a", "#8db0ff", "#c7a9ff", "#a4daff", "#c0caf5"]


def xterm256(n):
    if n < 8:
        return BASIC[n]
    if n < 16:
        return BRIGHT[n - 8]
    if n < 232:
        n -= 16
        lv = [0, 95, 135, 175, 215, 255]
        return f"#{lv[n // 36]:02x}{lv[(n // 6) % 6]:02x}{lv[n % 6]:02x}"
    g = 8 + (n - 232) * 10
    return f"#{g:02x}{g:02x}{g:02x}"


def ansi_to_html(text):
    out, st = [], {}

    def style():
        css = []
        if "fg" in st:
            css.append("color:" + st["fg"])
        if "bg" in st:
            css.append("background:" + st["bg"])
        if st.get("bold"):
            css.append("font-weight:700")
        if st.get("faint"):
            css.append("opacity:.6")
        if st.get("italic"):
            css.append("font-style:italic")
        if st.get("reverse"):
            css.append("filter:invert(1)")
        return ";".join(css)

    open_span = False
    for part in re.split(r"(\x1b\[[0-9;:]*m)", text):
        m = re.fullmatch(r"\x1b\[([0-9;:]*)m", part)
        if not m:
            if part:
                out.append(html.escape(part))
            continue
        codes = [int(c) if c else 0 for c in m.group(1).replace(":", ";").split(";")]
        i = 0
        while i < len(codes):
            c = codes[i]
            if c == 0:
                st = {}
            elif c == 1:
                st["bold"] = True
            elif c == 2:
                st["faint"] = True
            elif c == 3:
                st["italic"] = True
            elif c == 7:
                st["reverse"] = True
            elif c == 22:
                st.pop("bold", None), st.pop("faint", None)
            elif c == 23:
                st.pop("italic", None)
            elif c == 27:
                st.pop("reverse", None)
            elif 30 <= c <= 37:
                st["fg"] = BASIC[c - 30]
            elif 90 <= c <= 97:
                st["fg"] = BRIGHT[c - 90]
            elif 40 <= c <= 47:
                st["bg"] = BASIC[c - 40]
            elif 100 <= c <= 107:
                st["bg"] = BRIGHT[c - 100]
            elif c == 39:
                st.pop("fg", None)
            elif c == 49:
                st.pop("bg", None)
            elif c in (38, 48) and i + 1 < len(codes):
                key = "fg" if c == 38 else "bg"
                if codes[i + 1] == 2 and i + 4 < len(codes):
                    st[key] = "#{:02x}{:02x}{:02x}".format(*tuple(codes[i + 2 : i + 5]))
                    i += 4
                elif codes[i + 1] == 5 and i + 2 < len(codes):
                    st[key] = xterm256(codes[i + 2])
                    i += 2
            i += 1
        if open_span:
            out.append("</span>")
        s = style()
        open_span = bool(s)
        if s:
            out.append(f'<span style="{s}">')
    if open_span:
        out.append("</span>")
    return "".join(out)


def page(body):
    return f"""<!doctype html><meta charset="utf-8"><style>
body{{margin:0;background:#0d1117}}
.win{{margin:18px;border:1px solid #30363d;border-radius:10px;overflow:hidden;background:#1a1b26;display:inline-block}}
.bar{{height:30px;background:#21262d;display:flex;align-items:center;gap:8px;padding:0 12px}}
.bar i{{width:12px;height:12px;border-radius:50%;display:inline-block}}
pre{{width:{COLS}ch;margin:0;padding:12px 14px 14px;font:14px/1.3 'DejaVu Sans Mono','Menlo','Consolas',monospace;color:#c0caf5}}
</style>
<div class="win"><div class="bar"><i style="background:#ff5f56"></i><i style="background:#ffbd2e"></i><i style="background:#27c93f"></i></div>
<pre>{body}</pre></div>"""


def shoot(chromium, html_file, png, rows):
    width = int(COLS * 8.43) + 70
    height = int(rows * 18.2) + 100
    subprocess.run(
        [
            chromium,
            "--headless=new",
            "--no-sandbox",
            "--disable-gpu",
            "--hide-scrollbars",
            "--force-device-scale-factor=2",
            f"--window-size={width},{height}",
            f"--screenshot={png}",
            html_file.as_uri(),
        ],
        check=True,
        capture_output=True,
        timeout=60,
    )


def kill_demo_processes(tmp):
    """Stop anything still running from the demo (normally Q already did).
    Matches on the demo's private XDG_CACHE_HOME, so a real moonshell daemon
    started from the same binary is never touched."""
    marker = f"XDG_CACHE_HOME={tmp / 'cache'}".encode()
    for proc in Path("/proc").iterdir():
        if not proc.name.isdigit():
            continue
        try:
            if marker in (proc / "environ").read_bytes().split(b"\0"):
                os.kill(int(proc.name), 15)
        except (OSError, ValueError):
            pass


def yt_tui():
    venv = ROOT / ".venv" / "bin" / "yt-tui"
    return str(venv) if venv.exists() else shutil.which("yt-tui")


def run_lang(chromium, lang):
    out_dir = ROOT / "docs" / "img" / lang
    out_dir.mkdir(parents=True, exist_ok=True)
    loc = LOCALES.get(lang, f"{lang}.UTF-8")
    with tempfile.TemporaryDirectory(prefix="yt-") as tmp:
        tmux("kill-server", check=False)
        cmd = f"exec env LANG={loc} LANGUAGE={lang} HOME={shlex.quote(tmp)} {shlex.quote(yt_tui())} --lang {lang}"
        tmux("new-session", "-d", "-x", str(COLS), "-y", str(ROWS), "-c", tmp, cmd)
        time.sleep(3)
        shots = {"menu.png": capture()}
        keys("Enter")  # "Download videos"
        tmux("send-keys", "-l", "https://www.youtube.com/watch?v=dQw4w9WgXcQ")
        time.sleep(0.5)
        shots["urls.png"] = capture()
        tmux("kill-server", check=False)
        for name, raw in shots.items():
            html_file = Path(tmp) / "shot.html"
            html_file.write_text(page(ansi_to_html(raw)), encoding="utf-8")
            rows = len(raw.rstrip("\n").split("\n"))
            shoot(chromium, html_file, out_dir / name, rows)
            print("  ✓", (out_dir / name).relative_to(ROOT))


def main():
    for tool in ("tmux",):
        if not shutil.which(tool):
            sys.exit(f"{tool} is required")
    if not yt_tui():
        sys.exit("install yt-tui first: make install")
    chromium = (
        shutil.which("chromium")
        or shutil.which("google-chrome")
        or shutil.which("chromium-browser")
    )
    if not chromium:
        sys.exit("chromium or google-chrome is required")
    locales = ROOT / "src" / "yt_tui" / "locales"
    langs = sys.argv[1:] or ["en", *sorted(p.name for p in locales.iterdir() if p.is_dir())]
    for lang in langs:
        print(lang)
        run_lang(chromium, lang)


if __name__ == "__main__":
    main()
