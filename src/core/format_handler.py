"""
Manejador de formatos y calidades de video
"""

import subprocess
import json
import tempfile
import os
from typing import List, Dict, Tuple

try:
    from core.url_analyzer import clean_url_for_single_video
    from utils.video_info import format_size
    from config.settings import DEFAULT_QUALITY_OPTIONS, DEFAULT_FORMAT_CODES
except ImportError:
    from .url_analyzer import clean_url_for_single_video
    from ..utils.video_info import format_size
    from ..config.settings import DEFAULT_QUALITY_OPTIONS, DEFAULT_FORMAT_CODES


def get_available_formats(url: str) -> List[Dict]:
    """
    Obtiene los formatos disponibles para un video usando yt-dlp
    
    Args:
        url: URL del video
        
    Returns:
        Lista de diccionarios con información de formatos
    """
    try:
        # Limpiar URL primero para evitar problemas con playlists
        clean_url = clean_url_for_single_video(url)
        
        with tempfile.NamedTemporaryFile(mode='w+', delete=False) as temp:
            temp_name = temp.name
        
        # Agregar flag --no-playlist para asegurar video único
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
    except Exception:
        return []


def get_quality_options(url: str) -> Tuple[List[str], List[str]]:
    """
    Obtiene opciones de calidad formateadas y sus códigos de formato
    
    Args:
        url: URL del video
        
    Returns:
        Tupla con (opciones_de_calidad, códigos_de_formato)
    """
    formats = get_available_formats(url)
    
    if not formats:
        return (DEFAULT_QUALITY_OPTIONS.copy(), DEFAULT_FORMAT_CODES.copy())
    
    quality_options = ["Mejor calidad", "Solo audio (MP3)"]
    format_codes = ["best", "bestaudio"]
    
    seen_resolutions = set()
    for fmt in formats:
        # Saltar formatos solo de audio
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
    
    # Ordenar por resolución (mayor a menor)
    paired_list = sorted(
        zip(quality_options[2:], format_codes[2:]), 
        key=lambda x: int(x[0].split('p')[0]), 
        reverse=True
    )
    
    sorted_options = quality_options[:2] + [p[0] for p in paired_list]
    sorted_formats = format_codes[:2] + [p[1] for p in paired_list]
    
    return sorted_options, sorted_formats


def build_format_args(option: str, format_code: str = None, subtitle_lang: str = None) -> List[str]:
    """
    Construye argumentos de formato basados en la selección del usuario
    
    Args:
        option: Opción seleccionada por el usuario
        format_code: Código de formato específico
        subtitle_lang: Idioma de subtítulos
        
    Returns:
        Lista de argumentos para yt-dlp
    """
    format_args = []
    
    if "Video completo" in option:
        format_args = ["-f", format_code if format_code else "best"]
    elif "Solo audio" in option:
        format_args = [
            "-f", "bestaudio", 
            "--extract-audio", 
            "--audio-format", "mp3", 
            "--audio-quality", "0"
        ]
    elif "Video con subtítulos incrustados" in option:
        format_args = [
            "--write-auto-sub", 
            "--write-sub", 
            "--embed-subs", 
            "--sub-lang", subtitle_lang or "es", 
            "-f", format_code if format_code else "best"
        ]
    elif "Video y subtítulos por separado" in option:
        format_args = [
            "--write-auto-sub", 
            "--write-sub", 
            "--sub-lang", subtitle_lang or "es", 
            "-f", format_code if format_code else "best"
        ]
    elif "Solo subtítulos" in option:
        format_args = [
            "--write-auto-sub", 
            "--write-sub", 
            "--sub-lang", subtitle_lang or "es", 
            "--skip-download"
        ]
    
    return format_args


def get_format_description(option: str, quality: str = None, subtitle_lang: str = None) -> str:
    """
    Genera descripción del formato seleccionado
    
    Args:
        option: Opción seleccionada
        quality: Calidad seleccionada
        subtitle_lang: Idioma de subtítulos
        
    Returns:
        Descripción del formato
    """
    if "Solo audio" in option:
        return "Solo audio (MP3)"
    elif "Video completo" in option:
        return quality if quality else "Video completo - mejor calidad"
    elif "Video con subtítulos incrustados" in option:
        return f"Video con subtítulos incrustados ({subtitle_lang or 'es'})"
    elif "Video y subtítulos por separado" in option:
        return f"Video + subtítulos separados ({subtitle_lang or 'es'})"
    elif "Solo subtítulos" in option:
        return f"Solo subtítulos ({subtitle_lang or 'es'})"
    else:
        return "Formato personalizado"
