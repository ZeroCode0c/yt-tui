#!/home/spaceinvaders/WS/concepts/descargar_multimedia/.venv/bin/python

import subprocess
import os
from textual.app import App, ComposeResult
from textual.widgets import Static, Footer
from textual import events
from rich.text import Text
from typing import Callable, Optional, Any, List, Dict, Tuple
import json
import tempfile
import time
import threading
import sys
import urllib.parse
import re

class MenuSelector(App):
    CSS = """
    #menu-container {
        background: #0A192F;
        color: #64FFDA;
        border: round #1DE9B6;
        padding: 2 4;
        height: auto;
        width: auto;
        margin: 1 2;
    }
    
    Footer {
        background: #0A192F;
        color: #64FFDA;
    }
    """
    
    def __init__(self, opciones: list[str], titulo: str = "Select", on_change: Optional[Callable[[str, str], Any]] = None, show_footer: bool = True):
        self.opciones = opciones
        self.titulo = titulo
        self.resultado = None
        self.indice_actual = 0
        self.on_change = on_change
        self.show_footer = show_footer
        super().__init__()

    def compose(self) -> ComposeResult:
        yield Static(self._render_menu(), id="menu-container")
        if self.show_footer:
            yield Footer()

    def _render_menu(self) -> Text:
        text = Text()
        title = Text(f"❯ {self.titulo}", style="bold #1DE9B6")
        text.append(title)
        text.append("\n\n")
        
        for i, opcion in enumerate(self.opciones):
            if i == self.indice_actual:
                text.append("▶ ", style="bold #ffffff blink")
            else:
                text.append("  ")
            text.append(f"{opcion}\n")
        
        instructions = Text("\n↑/↓ Navegar • Enter Seleccionar • Esc Cancelar", style="dim #1DE9B6")
        text.append(instructions)
        return text

    def on_key(self, event: events.Key):
        prev_index = self.indice_actual
        if event.key == 'up':
            self.indice_actual = max(0, self.indice_actual - 1)
            self.query_one(Static).update(self._render_menu())
        elif event.key == 'down':
            self.indice_actual = min(len(self.opciones) - 1, self.indice_actual + 1)
            self.query_one(Static).update(self._render_menu())
        elif event.key == 'enter':
            self.resultado = self.opciones[self.indice_actual]
            self.exit()
        elif event.key == 'escape':
            self.exit()

        if self.on_change and prev_index != self.indice_actual:
            self.on_change(self.opciones[self.indice_actual], self.opciones[prev_index])

def selector(opciones: list[str], titulo: str = "Select", on_change: Optional[Callable[[str, str], Any]] = None) -> Optional[str]:
    app = MenuSelector(opciones, titulo, on_change)
    app.run()
    return app.resultado

def clean_url_for_single_video(url: str) -> str:
    """
    Clean URL to ensure only single video download.
    Removes playlist parameters if it's a specific video from playlist.
    """
    parsed = urllib.parse.urlparse(url)
    query_params = urllib.parse.parse_qs(parsed.query)
    
    # If it has both 'v' (video ID) and 'list' parameters, it's a single video from playlist
    if 'v' in query_params and 'list' in query_params:
        # Keep only the video ID, remove playlist parameters
        clean_params = {'v': query_params['v']}
        new_query = urllib.parse.urlencode(clean_params, doseq=True)
        clean_url = urllib.parse.urlunparse((
            parsed.scheme, parsed.netloc, parsed.path,
            parsed.params, new_query, parsed.fragment
        ))
        print(f"🔄 URL limpiada para video único:")
        print(f"   Original: {url}")
        print(f"   Limpia:   {clean_url}")
        return clean_url
    
    return url

def is_playlist_url(url: str) -> bool:
    """
    Determine if URL is a full playlist.
    Returns True only for full playlist URLs (without specific video).
    """
    parsed = urllib.parse.urlparse(url)
    query_params = urllib.parse.parse_qs(parsed.query)
    
    # Direct playlist URL
    if parsed.path.startswith('/playlist'):
        return True
    
    # Has list parameter but no specific video ID
    has_list = 'list' in query_params
    has_video = 'v' in query_params
    
    return has_list and not has_video

def analyze_url_type(url: str) -> str:
    """
    Analyze URL and return its type for user information.
    """
    parsed = urllib.parse.urlparse(url)
    query_params = urllib.parse.parse_qs(parsed.query)
    
    if parsed.path.startswith('/playlist'):
        return "PLAYLIST_COMPLETA"
    elif 'v' in query_params and 'list' in query_params:
        return "VIDEO_DE_PLAYLIST"
    elif 'v' in query_params:
        return "VIDEO_INDIVIDUAL"
    elif 'list' in query_params:
        return "PLAYLIST_COMPLETA"
    else:
        return "DESCONOCIDO"

def get_available_formats(url: str) -> List[Dict]:
    """Get available formats for a video using yt-dlp"""
    try:
        # Clean URL first to avoid playlist issues
        clean_url = clean_url_for_single_video(url)
        
        with tempfile.NamedTemporaryFile(mode='w+', delete=False) as temp:
            temp_name = temp.name
        
        # Add --no-playlist flag to ensure single video
        command = ["yt-dlp", "--dump-json", "--no-playlist", clean_url]
        
        with open(temp_name, 'w') as f:
            subprocess.run(command, stdout=f, stderr=subprocess.DEVNULL)
        
        with open(temp_name, 'r') as f:
            data = f.read().strip()
        
        os.unlink(temp_name)
        
        if not data:
            return []
        
        formats = []
        for line in data.split('\n'):
            try:
                video_data = json.loads(line)
                if 'formats' in video_data:
                    formats = video_data['formats']
                    break
            except json.JSONDecodeError:
                continue
        
        return formats
    except:
        return []

def format_size(size_bytes: int) -> str:
    """Format bytes to human-readable size"""
    if size_bytes is None:
        return "Unknown"
    
    for unit in ['B', 'KB', 'MB', 'GB']:
        if size_bytes < 1024.0 or unit == 'GB':
            break
        size_bytes /= 1024.0
    
    return f"{size_bytes:.1f} {unit}"

def get_quality_options(url: str) -> Tuple[List[str], List[str]]:
    """Get formatted quality options and their format codes"""
    formats = get_available_formats(url)
    
    if not formats:
        return (
            ["Mejor calidad", "720p", "480p", "360p", "Solo audio (MP3)"],
            ["best", "bestvideo[height<=720]+bestaudio", "bestvideo[height<=480]+bestaudio", "bestvideo[height<=360]+bestaudio", "bestaudio"]
        )
    
    quality_options = ["Mejor calidad", "Solo audio (MP3)"]
    format_codes = ["best", "bestaudio"]
    
    seen_resolutions = set()
    for fmt in formats:
        if fmt.get('vcodec') == 'none':
            continue
            
        height = fmt.get('height')
        if height and height not in seen_resolutions:
            seen_resolutions.add(height)
            
            filesize = fmt.get('filesize')
            size_str = f" (~{format_size(filesize)})" if filesize else ""
            
            quality_str = f"{height}p{size_str}"
            quality_options.append(quality_str)
            format_codes.append(f"bestvideo[height<={height}]+bestaudio/best[height<={height}]")
    
    paired_list = sorted(zip(quality_options[2:], format_codes[2:]), 
                         key=lambda x: int(x[0].split('p')[0]), 
                         reverse=True)
    
    sorted_options = quality_options[:2] + [p[0] for p in paired_list]
    sorted_formats = format_codes[:2] + [p[1] for p in paired_list]
    
    return sorted_options, sorted_formats

def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')

def show_banner():
    banner = """
╭──────────────────────────────────────────────────╮
│                                                  │
│            YouTube Downloader                     │
│                                                  │
╰──────────────────────────────────────────────────╯
    """
    print(banner)

def print_separator():
    print("─" * 60)

def get_video_title(url: str) -> str:
    """Get video title safely"""
    try:
        # Clean URL and add --no-playlist to ensure single video
        clean_url = clean_url_for_single_video(url)
        result = subprocess.run(
            ["yt-dlp", "--get-title", "--no-playlist", clean_url], 
            capture_output=True, 
            text=True, 
            timeout=10
        )
        if result.returncode == 0 and result.stdout.strip():
            return result.stdout.strip()[:70] + ('...' if len(result.stdout.strip()) > 70 else '')
    except:
        pass
    return "Título no disponible"

def collect_urls() -> List[str]:
    """Collect URLs from user input until empty line"""
    urls = []
    print("\n📝 Introduce las URLs (línea vacía para terminar):")
    print("   Puedes pegar múltiples URLs una por línea")
    print_separator()
    
    counter = 1
    while True:
        try:
            url = input(f"URL {counter}: ").strip()
            if not url:
                break
            urls.append(url)
            counter += 1
        except KeyboardInterrupt:
            print("\n\n🛑 Entrada cancelada")
            return []
    
    return urls
