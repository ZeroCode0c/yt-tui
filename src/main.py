"""
Aplicación principal del descargador de multimedia
"""

import sys
import os
from typing import List

# Agregar el directorio src al path si no está
if __name__ == "__main__":
    current_dir = os.path.dirname(os.path.abspath(__file__))
    parent_dir = os.path.dirname(current_dir)
    if parent_dir not in sys.path:
        sys.path.insert(0, parent_dir)

try:
    from ui import selector, clear_screen, show_banner
    from core import analyze_url_type, get_quality_options, is_playlist_url
    from core.format_handler import build_format_args, get_format_description
    from core.downloader import batch_download_videos, check_ytdlp_installation
    from utils import select_download_directory, collect_urls
    from config.settings import URL_TYPES, SUBTITLE_LANGUAGES
except ImportError:
    # Fallback para importaciones relativas
    from .ui import selector, clear_screen, show_banner
    from .core import analyze_url_type, get_quality_options, is_playlist_url
    from .core.format_handler import build_format_args, get_format_description
    from .core.downloader import batch_download_videos, check_ytdlp_installation
    from .utils import select_download_directory, collect_urls
    from .config.settings import URL_TYPES, SUBTITLE_LANGUAGES


def get_subtitle_language():
    """Obtiene la selección de idioma de subtítulos"""
    opciones_idioma = ["1. Español", "2. Inglés", "3. Español e Inglés", "4. Volver"]
    
    idioma = selector(opciones=opciones_idioma, titulo="Idioma de Subtítulos")
    
    if idioma is None or "4. Volver" in idioma:
        return None
        
    if "1. Español" in idioma:
        return "es"
    elif "2. Inglés" in idioma:
        return "en" 
    else:
        return "es,en"


def process_batch_download():
    """Procesa descarga por lotes de videos"""
    print("» Descarga por lotes de videos")
    
    # Recopilar URLs
    urls = collect_urls()
    if not urls:
        return None
        
    print(f"\n📋 URLs recopiladas: {len(urls)}")
    
    # Analizar cada URL para mostrar qué se descargará
    for i, url in enumerate(urls, 1):
        url_type = analyze_url_type(url)
        type_desc = URL_TYPES.get(url_type, URL_TYPES["DESCONOCIDO"])
        print(f"  {i}. {type_desc}")
        print(f"      {url[:70]}{'...' if len(url) > 70 else ''}")
    
    # Pedir confirmación
    confirm = input(f"\n¿Proceder con la descarga? (s/N): ").strip().lower()
    if confirm not in ['s', 'si', 'sí', 'y', 'yes']:
        return None
        
    return urls


def process_playlist_download():
    """Procesa descarga de playlist completa"""
    print("» Descarga de playlist completa")
    playlist_url = input("\nIntroduce la URL de la playlist: ").strip()
    if not playlist_url:
        print("\n❌ URL inválida")
        input("\nPresiona Enter para continuar...")
        return None
    return [playlist_url]


def get_download_options(urls: List[str], is_playlist_mode: bool):
    """Obtiene las opciones de descarga del usuario"""
    opciones_descarga = [
        "1. Video completo",
        "2. Solo audio (MP3)",        
        "3. Video con subtítulos incrustados",
        "4. Video y subtítulos por separado",
        "5. Solo subtítulos",
        "6. Volver al menú principal"
    ]
    
    opcion = selector(opciones=opciones_descarga, titulo="Opciones de Descarga")
    
    if opcion is None or "6. Volver" in opcion:
        return None, None, None
    
    # Obtener opciones de formato
    format_code = None
    format_description = ""
    subtitle_lang = None
    
    # Para opciones que requieren subtítulos
    if any(sub in opcion for sub in ["subtítulos", "Solo subtítulos"]):
        subtitle_lang = get_subtitle_language()
        if subtitle_lang is None:
            return None, None, None
    
    # Para opciones de video, obtener calidad si es video único
    if opcion in ["1. Video completo", "3. Video con subtítulos", "4. Video y subtítulos"]:
        # Solo mostrar opciones de calidad para videos únicos
        if not is_playlist_mode and len(urls) == 1 and not is_playlist_url(urls[0]):
            print("\n🔍 Analizando formatos disponibles...")
            quality_options, format_codes = get_quality_options(urls[0])
            
            calidad = selector(opciones=quality_options, titulo="Selecciona la Calidad")
            
            if calidad is None:
                return None, None, None
                
            idx = quality_options.index(calidad)
            format_code = format_codes[idx]
            
            if "Solo audio" in calidad:
                opcion = "2. Solo audio (MP3)"
                format_description = "Solo audio (MP3)"
            else:
                format_description = calidad
        else:
            format_code = "best"
            format_description = "Mejor calidad disponible"
    
    # Construir argumentos de formato
    format_args = build_format_args(opcion, format_code, subtitle_lang)
    
    # Generar descripción si no se ha establecido
    if not format_description:
        format_description = get_format_description(opcion, format_code, subtitle_lang)
    
    return format_args, format_description, opcion


def handle_playlist_options(format_args: List[str], format_description: str):
    """Maneja opciones específicas de playlist"""
    opciones_playlist = ["1. Descargar toda la playlist", "2. Seleccionar rango (ej: 1-5)", "3. Volver"]
    
    pl_opcion = selector(opciones=opciones_playlist, titulo="Opciones de Playlist")
    
    if pl_opcion is None or "3. Volver" in pl_opcion:
        return None, None
        
    if "2. Seleccionar rango" in pl_opcion:
        rango = input("\nIntroduce el rango (ej: 1-5, 7, 9): ").strip()
        if rango:
            format_args.extend(["--playlist-items", rango])
            format_description += f" (rango: {rango})"
    
    return format_args, format_description


def main():
    """Función principal de la aplicación"""
    while True:
        clear_screen()
        show_banner()
        
        opciones_principales = [
            "1. Descarga por lotes (múltiples videos)",
            "2. Descargar playlist completa",  
            "3. Salir"
        ]
        
        accion = selector(opciones=opciones_principales, titulo="Descargador de Videos YouTube")
        
        if accion is None or "3. Salir" in accion:
            break
            
        clear_screen()
        show_banner()
        
        urls = []
        is_playlist_mode = False
        
        if "1. Descarga por lotes" in accion:
            urls = process_batch_download()
            if not urls:
                continue
                
        elif "2. Descargar playlist" in accion:
            urls = process_playlist_download()
            if not urls:
                continue
            is_playlist_mode = True
        
        # Verificar instalación de yt-dlp
        if not check_ytdlp_installation():
            print("\n❌ Error: yt-dlp no está instalado. Instálalo con: pip install yt-dlp")
            input("\nPresiona Enter para continuar...")
            continue
        
        # Obtener opciones de descarga
        format_args, format_description, opcion = get_download_options(urls, is_playlist_mode)
        if format_args is None:
            continue
        
        # Selección de directorio
        directorio = select_download_directory()
        if directorio is None:
            continue
        
        # Opciones de playlist (solo para modo playlist explícito)
        if is_playlist_mode:
            format_args, format_description = handle_playlist_options(format_args, format_description)
            if format_args is None:
                continue
        
        # Preparar opciones
        options = {
            'directorio': directorio,
            'format_args': format_args,
            'format_description': format_description
        }
        
        clear_screen()
        show_banner()
        
        try:
            batch_download_videos(urls, options)
        except KeyboardInterrupt:
            print("\n🛑 Descarga cancelada por el usuario")
        
        input("\nPresiona Enter para continuar...")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        clear_screen()
        print("\n👋 ¡Hasta pronto!")
