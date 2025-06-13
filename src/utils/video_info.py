"""
Utilidades para obtener información de videos
"""

import subprocess
from typing import Optional

try:
    from config.settings import TITLE_FETCH_TIMEOUT
    from core.url_analyzer import clean_url_for_single_video
except ImportError:
    from ..config.settings import TITLE_FETCH_TIMEOUT
    from ..core.url_analyzer import clean_url_for_single_video


def get_video_title(url: str) -> str:
    """
    Obtiene el título de un video de forma segura
    
    Args:
        url: URL del video
        
    Returns:
        Título del video o mensaje por defecto si no se puede obtener
    """
    try:
        # Limpiar URL y agregar --no-playlist para asegurar video único
        clean_url = clean_url_for_single_video(url)
        result = subprocess.run(
            ["yt-dlp", "--get-title", "--no-playlist", clean_url], 
            capture_output=True, 
            text=True, 
            timeout=TITLE_FETCH_TIMEOUT
        )
        if result.returncode == 0 and result.stdout.strip():
            title = result.stdout.strip()
            # Truncar título si es muy largo
            return title[:70] + ('...' if len(title) > 70 else '')
    except Exception:
        pass
    return "Título no disponible"


def format_size(size_bytes: Optional[int]) -> str:
    """
    Formatea bytes a tamaño legible para humanos
    
    Args:
        size_bytes: Tamaño en bytes
        
    Returns:
        Tamaño formateado como string
    """
    if size_bytes is None:
        return "Desconocido"
    
    for unit in ['B', 'KB', 'MB', 'GB']:
        if size_bytes < 1024.0 or unit == 'GB':
            break
        size_bytes /= 1024.0
    
    return f"{size_bytes:.1f} {unit}"


def get_video_duration(url: str) -> Optional[str]:
    """
    Obtiene la duración de un video
    
    Args:
        url: URL del video
        
    Returns:
        Duración formateada o None si no se puede obtener
    """
    try:
        clean_url = clean_url_for_single_video(url)
        result = subprocess.run(
            ["yt-dlp", "--get-duration", "--no-playlist", clean_url], 
            capture_output=True, 
            text=True, 
            timeout=TITLE_FETCH_TIMEOUT
        )
        if result.returncode == 0 and result.stdout.strip():
            return result.stdout.strip()
    except Exception:
        pass
    return None


def get_video_info(url: str) -> dict:
    """
    Obtiene información completa de un video
    
    Args:
        url: URL del video
        
    Returns:
        Diccionario con información del video
    """
    info = {
        'title': get_video_title(url),
        'duration': get_video_duration(url),
        'url': url
    }
    
    return info
