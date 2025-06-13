"""
Motor de descarga de videos
"""

import subprocess
import sys
import time
from typing import List, Dict

try:
    from core.url_analyzer import analyze_url_type, clean_url_for_single_video
    from utils.video_info import get_video_title
    from ui.display import print_separator, format_time
    from config.settings import YTDLP_COMMON_ARGS, DOWNLOAD_PAUSE_SECONDS
except ImportError:
    from .url_analyzer import analyze_url_type, clean_url_for_single_video
    from ..utils.video_info import get_video_title
    from ..ui.display import print_separator, format_time
    from ..config.settings import YTDLP_COMMON_ARGS, DOWNLOAD_PAUSE_SECONDS


def download_with_verbose_output(command: List[str], url: str, index: int, total: int) -> bool:
    """
    Ejecuta comando de descarga con salida verbosa
    
    Args:
        command: Comando a ejecutar
        url: URL del video
        index: Índice actual de descarga
        total: Total de descargas
        
    Returns:
        True si la descarga fue exitosa
    """
    print(f"\n{'='*60}")
    print(f"🎬 DESCARGA {index}/{total}")
    print(f"🔗 URL: {url}")
    
    # Obtener título del video
    title = get_video_title(url)
    print(f"📺 Título: {title}")
    
    print(f"⚡ Comando: {' '.join(command)}")
    print_separator()
    
    try:
        # Ejecutar comando con salida en tiempo real
        process = subprocess.Popen(
            command,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            universal_newlines=True,
            bufsize=1
        )
        
        # Imprimir salida en tiempo real
        for line in process.stdout:
            print(f"📥 {line.rstrip()}")
            sys.stdout.flush()
        
        process.wait()
        
        if process.returncode == 0:
            print(f"\n✅ DESCARGA {index} COMPLETADA CON ÉXITO")
            return True
        else:
            print(f"\n❌ DESCARGA {index} FALLÓ (código: {process.returncode})")
            return False
            
    except subprocess.TimeoutExpired:
        print(f"\n⏱️ DESCARGA {index} CANCELADA POR TIMEOUT")
        process.kill()
        return False
    except Exception as e:
        print(f"\n💥 ERROR EN DESCARGA {index}: {str(e)}")
        return False


def download_playlist(url: str, options: Dict) -> bool:
    """
    Descarga una playlist completa con manejo especializado

    Args:
        url: URL de la playlist
        options: Diccionario con opciones de descarga

    Returns:
        True si la descarga fue exitosa
    """
    print(f"\n🚀 INICIANDO DESCARGA DE PLAYLIST")
    print(f"🔗 URL: {url}")
    print(f"📂 Directorio: {options['directorio']}")
    print(f"🎯 Formato: {options['format_description']}")
    print("="*60)

    # Construir comando para playlist
    comando = ["yt-dlp", "-P", options['directorio']]
    comando.extend(options['format_args'])
    comando.extend(YTDLP_COMMON_ARGS)

    # Flags específicos para playlists
    comando.extend([
        "--yes-playlist",           # Forzar descarga de playlist completa
        "--no-flat-playlist",       # Extraer completamente los videos (no solo metadatos)
        "--ignore-errors",          # Continuar si algún video falla
        "--no-abort-on-error"       # No abortar toda la playlist por un error
    ])

    # Agregar información de progreso específica para playlists
    if "--progress" not in comando:
        comando.append("--progress")

    comando.append(url)

    print(f"⚡ Comando: {' '.join(comando)}")
    print_separator()

    try:
        # Ejecutar comando con salida en tiempo real
        process = subprocess.Popen(
            comando,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            universal_newlines=True,
            bufsize=1
        )

        # Imprimir salida en tiempo real
        for line in process.stdout:
            print(f"📥 {line.rstrip()}")
            sys.stdout.flush()

        process.wait()

        if process.returncode == 0:
            print(f"\n✅ PLAYLIST DESCARGADA CON ÉXITO")
            return True
        else:
            print(f"\n❌ DESCARGA DE PLAYLIST FALLÓ (código: {process.returncode})")
            return False

    except subprocess.TimeoutExpired:
        print(f"\n⏱️ DESCARGA DE PLAYLIST CANCELADA POR TIMEOUT")
        process.kill()
        return False
    except Exception as e:
        print(f"\n💥 ERROR EN DESCARGA DE PLAYLIST: {str(e)}")
        return False


def batch_download_videos(urls: List[str], options: Dict, force_playlist_mode: bool = False) -> None:
    """
    Descarga múltiples videos con salida verbosa

    Args:
        urls: Lista de URLs a descargar
        options: Diccionario con opciones de descarga
        force_playlist_mode: Si True, trata todas las URLs como playlists
    """
    if not urls:
        print("\n⚠️ No hay URLs para descargar")
        return

    successful = 0
    failed = 0
    start_time = time.time()

    # Verificar si hay playlists en las URLs
    playlist_urls = []
    video_urls = []

    for url in urls:
        url_type = analyze_url_type(url)

        # Si está en modo playlist forzado, tratar URLs con 'list=' como playlists
        if force_playlist_mode and 'list=' in url:
            playlist_urls.append(url)
            print(f"🔄 Tratando como playlist (modo forzado): {url[:50]}...")
        elif url_type == "PLAYLIST_COMPLETA":
            playlist_urls.append(url)
        else:
            video_urls.append(url)

    total_items = len(playlist_urls) + len(video_urls)
    current_item = 0

    print(f"\n🚀 INICIANDO DESCARGA POR LOTES")
    print(f"📊 Total de elementos: {total_items}")
    print(f"📋 Playlists: {len(playlist_urls)}")
    print(f"🎬 Videos individuales: {len(video_urls)}")
    print(f"📂 Directorio: {options['directorio']}")
    print(f"🎯 Formato: {options['format_description']}")
    if force_playlist_mode:
        print(f"🔄 Modo playlist forzado: ACTIVADO")
    print("="*60)

    # Mostrar detalles de clasificación para depuración
    if playlist_urls:
        print(f"\n📋 PLAYLISTS DETECTADAS:")
        for i, purl in enumerate(playlist_urls, 1):
            print(f"   {i}. {purl[:60]}{'...' if len(purl) > 60 else ''}")

    if video_urls:
        print(f"\n🎬 VIDEOS INDIVIDUALES DETECTADOS:")
        for i, vurl in enumerate(video_urls, 1):
            print(f"   {i}. {vurl[:60]}{'...' if len(vurl) > 60 else ''}")

    print("="*60)

    # Descargar playlists primero
    for playlist_url in playlist_urls:
        current_item += 1
        print(f"\n📋 PROCESANDO PLAYLIST {current_item}/{total_items}")

        if download_playlist(playlist_url, options):
            successful += 1
        else:
            failed += 1

        # Pausa entre descargas
        if current_item < total_items:
            print(f"\n⏸️ Pausa de {DOWNLOAD_PAUSE_SECONDS} segundos antes del siguiente elemento...")
            time.sleep(DOWNLOAD_PAUSE_SECONDS)

    # Descargar videos individuales
    for video_url in video_urls:
        current_item += 1
        url_type = analyze_url_type(video_url)
        final_url = video_url

        # Construir comando para cada URL
        comando = ["yt-dlp", "-P", options['directorio']]
        comando.extend(options['format_args'])
        comando.extend(YTDLP_COMMON_ARGS)

        # Agregar flags apropiados basados en el tipo de URL
        if url_type == "VIDEO_DE_PLAYLIST" or url_type == "VIDEO_INDIVIDUAL":
            # Para videos individuales (incluyendo los de playlists), limpiar URL y agregar --no-playlist
            final_url = clean_url_for_single_video(video_url)
            comando.append("--no-playlist")
            print(f"\n📹 Detectado: Video individual")

        comando.append(final_url)

        print(f"\n⏳ Preparando descarga {current_item}/{total_items}...")

        if download_with_verbose_output(comando, final_url, current_item, total_items):
            successful += 1
        else:
            failed += 1

        # Pausa corta entre descargas
        if current_item < total_items:
            print(f"\n⏸️ Pausa de {DOWNLOAD_PAUSE_SECONDS} segundos antes del siguiente video...")
            time.sleep(DOWNLOAD_PAUSE_SECONDS)

    # Resumen final
    elapsed_time = time.time() - start_time
    print(f"\n{'='*60}")
    print(f"📋 RESUMEN FINAL")
    print(f"✅ Exitosas: {successful}")
    print(f"❌ Fallidas: {failed}")
    print(f"⏱️ Tiempo total: {format_time(elapsed_time)}")
    print(f"📂 Archivos guardados en: {options['directorio']}")
    print("="*60)


def check_ytdlp_installation() -> bool:
    """
    Verifica si yt-dlp está instalado
    
    Returns:
        True si yt-dlp está disponible
    """
    try:
        subprocess.run(["yt-dlp", "--version"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return True
    except FileNotFoundError:
        return False


def get_ytdlp_version() -> str:
    """
    Obtiene la versión de yt-dlp instalada
    
    Returns:
        Versión de yt-dlp o mensaje de error
    """
    try:
        result = subprocess.run(
            ["yt-dlp", "--version"], 
            capture_output=True, 
            text=True
        )
        if result.returncode == 0:
            return result.stdout.strip()
    except Exception:
        pass
    return "No disponible"
