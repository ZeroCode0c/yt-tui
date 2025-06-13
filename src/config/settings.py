"""
Configuración y constantes para el descargador de multimedia
"""

# Configuración de la aplicación
APP_NAME = "YouTube Downloader"
APP_VERSION = "2.0.0"

# Configuración de la interfaz
UI_COLORS = {
    'background': '#0A192F',
    'primary': '#64FFDA',
    'accent': '#1DE9B6',
    'text': '#ffffff'
}

# Configuración de descarga
DEFAULT_QUALITY_OPTIONS = [
    "Mejor calidad", 
    "720p", 
    "480p", 
    "360p", 
    "Solo audio (MP3)"
]

DEFAULT_FORMAT_CODES = [
    "best", 
    "bestvideo[height<=720]+bestaudio", 
    "bestvideo[height<=480]+bestaudio", 
    "bestvideo[height<=360]+bestaudio", 
    "bestaudio"
]

# Configuración de yt-dlp
YTDLP_COMMON_ARGS = [
    "--progress", 
    "--console-title", 
    "--no-overwrites"
]

# Tipos de URL
URL_TYPES = {
    "VIDEO_INDIVIDUAL": "🎬 VIDEO INDIVIDUAL",
    "VIDEO_DE_PLAYLIST": "🎬 VIDEO DE PLAYLIST (solo este video)",
    "PLAYLIST_COMPLETA": "📋 PLAYLIST COMPLETA (todos los videos)",
    "DESCONOCIDO": "❓ TIPO DESCONOCIDO"
}

# Configuración de idiomas para subtítulos
SUBTITLE_LANGUAGES = {
    "es": "Español",
    "en": "Inglés",
    "es,en": "Español e Inglés"
}

# Configuración de timeouts
TITLE_FETCH_TIMEOUT = 10
DOWNLOAD_PAUSE_SECONDS = 2

# Configuración de archivos temporales
TEMP_FILE_PREFIX = "ytdl_"
