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
    print("\n🌐 IDIOMAS DE SUBTÍTULOS DISPONIBLES:")
    print("   🇪🇸 Español - Subtítulos en español")
    print("   🇺🇸 Inglés - Subtítulos en inglés")
    print("   🌍 Ambos - Español e inglés (si están disponibles)")
    print("\n💡 NOTA: No todos los videos tienen subtítulos en todos los idiomas")
    print()

    opciones_idioma = [
        "🇪🇸 Español",
        "🇺🇸 Inglés",
        "🌍 Español e Inglés",
        "🔙 Volver"
    ]

    idioma = selector(opciones=opciones_idioma, titulo="¿Qué idioma de subtítulos prefieres?")

    if idioma is None or "🔙 Volver" in idioma:
        return None

    if "🇪🇸 Español" in idioma:
        return "es"
    elif "🇺🇸 Inglés" in idioma:
        return "en"
    else:
        return "es,en"


def process_batch_download():
    """Procesa descarga por lotes de videos"""
    print("\n🎬 DESCARGA POR LOTES DE VIDEOS")
    print("="*50)
    print("Puedes descargar múltiples videos y playlists a la vez.")
    print("Cada URL se procesará según su tipo automáticamente.\n")

    # Recopilar URLs
    urls = collect_urls()
    if not urls:
        return None

    print(f"\n📋 URLs RECOPILADAS: {len(urls)}")
    print("─"*40)

    # Analizar cada URL para mostrar qué se descargará
    video_count = 0
    playlist_count = 0

    for i, url in enumerate(urls, 1):
        url_type = analyze_url_type(url)
        type_desc = URL_TYPES.get(url_type, URL_TYPES["DESCONOCIDO"])

        if url_type == "PLAYLIST_COMPLETA":
            playlist_count += 1
        else:
            video_count += 1

        print(f"  {i:2d}. {type_desc}")
        print(f"      {url[:65]}{'...' if len(url) > 65 else ''}")

    print("\n📊 RESUMEN:")
    print(f"   🎬 Videos individuales: {video_count}")
    print(f"   📋 Playlists completas: {playlist_count}")

    if playlist_count > 0:
        print(f"\n⚠️  NOTA: Las playlists pueden contener muchos videos.")
        print(f"   Considera usar la opción de rango si es necesario.")

    # Pedir confirmación
    print("\n" + "─"*40)
    confirm = input(f"¿Proceder con la descarga? (s/N): ").strip().lower()
    if confirm not in ['s', 'si', 'sí', 'y', 'yes']:
        return None

    return urls


def process_playlist_download():
    """Procesa descarga de playlist completa"""
    print("\n📋 DESCARGA DE PLAYLIST COMPLETA")
    print("="*50)
    print("Descarga todos los videos de una playlist de YouTube.")
    print("Puedes especificar un rango si no quieres descargar toda la playlist.\n")

    print("💡 EJEMPLOS DE URLs DE PLAYLIST:")
    print("   • https://www.youtube.com/playlist?list=PLxxxxxx")
    print("   • https://www.youtube.com/watch?v=xxxxx&list=PLxxxxxx")
    print()

    playlist_url = input("🔗 Introduce la URL de la playlist: ").strip()
    if not playlist_url:
        print("\n❌ URL inválida")
        input("\nPresiona Enter para continuar...")
        return None

    # Validar que sea una URL de YouTube
    try:
        from core.url_analyzer import validate_youtube_url
        if not validate_youtube_url(playlist_url):
            print("\n❌ La URL no parece ser de YouTube")
            input("\nPresiona Enter para continuar...")
            return None
    except ImportError:
        pass  # Si no se puede importar, continuar sin validación

    # Analizar el tipo de URL
    url_type = analyze_url_type(playlist_url)
    if url_type == "VIDEO_DE_PLAYLIST":
        print("\n⚠️  NOTA: Esta URL apunta a un video específico de una playlist.")
        print("   Se descargará toda la playlist, no solo este video.")
        confirm = input("   ¿Continuar? (s/N): ").strip().lower()
        if confirm not in ['s', 'si', 'sí', 'y', 'yes']:
            return None
    elif url_type != "PLAYLIST_COMPLETA":
        print(f"\n⚠️  ADVERTENCIA: Esta URL no parece ser una playlist ({url_type})")
        print("   Se intentará procesar como playlist de todas formas.")
        confirm = input("   ¿Continuar? (s/N): ").strip().lower()
        if confirm not in ['s', 'si', 'sí', 'y', 'yes']:
            return None

    print(f"\n✅ URL de playlist válida detectada")
    return [playlist_url]


def get_download_options(urls: List[str], is_playlist_mode: bool):
    """Obtiene las opciones de descarga del usuario"""
    print("\n🎯 OPCIONES DE DESCARGA DISPONIBLES:")
    print("   📹 Video completo - Descarga video en la mejor calidad")
    print("   🎵 Solo audio - Extrae audio en formato MP3 de alta calidad")
    print("   📝 Con subtítulos - Video con subtítulos incrustados")
    print("   📄 Subtítulos separados - Video + archivos de subtítulos")
    print("   📋 Solo subtítulos - Descarga únicamente los subtítulos")
    print()

    opciones_descarga = [
        "📹 Video completo (mejor calidad)",
        "🎵 Solo audio (MP3)",
        "📝 Video con subtítulos incrustados",
        "📄 Video y subtítulos por separado",
        "📋 Solo subtítulos",
        "🔙 Volver al menú principal"
    ]

    opcion = selector(opciones=opciones_descarga, titulo="¿Qué formato deseas descargar?")

    if opcion is None or "🔙 Volver" in opcion:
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
    if any(keyword in opcion for keyword in ["📹 Video completo", "📝 Video con subtítulos", "📄 Video y subtítulos"]):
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
                opcion = "🎵 Solo audio (MP3)"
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
    print("\n📋 OPCIONES DE PLAYLIST:")
    print("   🎬 Toda la playlist - Descarga todos los videos")
    print("   🎯 Rango específico - Descarga solo algunos videos")
    print("   📊 Ejemplos de rangos:")
    print("      • 1-10    (videos del 1 al 10)")
    print("      • 5,8,12  (videos 5, 8 y 12)")
    print("      • 1-5,10  (videos 1 al 5 y el 10)")
    print()

    opciones_playlist = [
        "🎬 Descargar toda la playlist",
        "🎯 Seleccionar rango específico",
        "🔙 Volver"
    ]

    pl_opcion = selector(opciones=opciones_playlist, titulo="¿Qué parte de la playlist descargar?")

    if pl_opcion is None or "🔙 Volver" in pl_opcion:
        return None, None

    if "🎯 Seleccionar rango" in pl_opcion:
        print("\n📝 ESPECIFICAR RANGO:")
        print("   Ejemplos válidos:")
        print("   • 1-10     → Videos del 1 al 10")
        print("   • 5,8,12   → Videos 5, 8 y 12 específicamente")
        print("   • 1-5,10   → Videos 1 al 5 más el video 10")
        print("   • 1:10:2   → Videos 1, 3, 5, 7, 9 (cada 2)")
        print()

        rango = input("🎯 Introduce el rango: ").strip()
        if rango:
            format_args.extend(["--playlist-items", rango])
            format_description += f" (rango: {rango})"
            print(f"\n✅ Configurado para descargar rango: {rango}")
        else:
            print("\n⚠️  Rango vacío, se descargará toda la playlist")
    else:
        print(f"\n✅ Configurado para descargar toda la playlist")

    return format_args, format_description


def show_main_menu():
    """Muestra información del menú principal"""
    print("\n🎯 OPCIONES DISPONIBLES:")
    print("   • Descarga individual o por lotes de videos")
    print("   • Descarga completa de playlists de YouTube")
    print("   • Múltiples formatos: video, audio, subtítulos")
    print("   • Selección de calidad de video")
    print("   • Descarga con progreso en tiempo real")
    print("\n" + "─"*50)


def show_help_info():
    """Muestra información de ayuda"""
    clear_screen()
    show_banner()

    print("\n📚 INFORMACIÓN Y AYUDA")
    print("="*50)

    print("\n🎬 TIPOS DE URL SOPORTADAS:")
    print("   • Videos individuales: https://www.youtube.com/watch?v=VIDEO_ID")
    print("   • Videos de playlist: https://www.youtube.com/watch?v=VIDEO_ID&list=PLAYLIST_ID")
    print("   • Playlists completas: https://www.youtube.com/playlist?list=PLAYLIST_ID")
    print("   • URLs cortas: https://youtu.be/VIDEO_ID")

    print("\n🎯 FORMATOS DISPONIBLES:")
    print("   • Video completo (mejor calidad disponible)")
    print("   • Solo audio en formato MP3")
    print("   • Video con subtítulos incrustados")
    print("   • Video y subtítulos por separado")
    print("   • Solo subtítulos")

    print("\n🔧 CARACTERÍSTICAS:")
    print("   • Descarga por lotes de múltiples videos")
    print("   • Descarga completa de playlists")
    print("   • Selección de calidad de video")
    print("   • Soporte para subtítulos en español e inglés")
    print("   • Progreso en tiempo real")
    print("   • Manejo de errores robusto")

    print("\n💡 CONSEJOS:")
    print("   • Para playlists grandes, considera usar rangos específicos")
    print("   • La descarga de audio es más rápida que video completo")
    print("   • Los subtítulos automáticos pueden no estar disponibles para todos los videos")
    print("   • Asegúrate de tener suficiente espacio en disco")

    print("\n⚠️  REQUISITOS:")
    print("   • yt-dlp instalado (pip install yt-dlp)")
    print("   • Conexión a internet estable")
    print("   • Permisos de escritura en el directorio de descarga")

    input("\n📖 Presiona Enter para volver al menú principal...")


def process_quick_audio_download():
    """Procesa descarga rápida de audio"""
    clear_screen()
    show_banner()

    print("\n🎵 DESCARGA RÁPIDA DE AUDIO (MP3)")
    print("="*50)
    print("Esta opción descarga solo el audio en formato MP3 de alta calidad.")
    print("Es más rápida que descargar video completo.\n")

    # Recopilar URLs
    urls = collect_urls()
    if not urls:
        return

    # Verificar instalación de yt-dlp
    if not check_ytdlp_installation():
        print("\n❌ Error: yt-dlp no está instalado. Instálalo con: pip install yt-dlp")
        input("\nPresiona Enter para continuar...")
        return

    # Selección de directorio
    directorio = select_download_directory()
    if directorio is None:
        return

    # Configurar opciones para audio
    format_args = ["-f", "bestaudio", "--extract-audio", "--audio-format", "mp3", "--audio-quality", "0"]
    format_description = "Solo audio (MP3) - Alta calidad"

    options = {
        'directorio': directorio,
        'format_args': format_args,
        'format_description': format_description
    }

    clear_screen()
    show_banner()

    try:
        batch_download_videos(urls, options, force_playlist_mode=False)
    except KeyboardInterrupt:
        print("\n🛑 Descarga cancelada por el usuario")

    input("\nPresiona Enter para continuar...")


def main():
    """Función principal de la aplicación"""
    while True:
        clear_screen()
        show_banner()
        show_main_menu()

        opciones_principales = [
            "🎬 Descarga por lotes (múltiples videos)",
            "📋 Descargar playlist completa",
            "🎵 Descarga rápida de audio (MP3)",
            "ℹ️  Información y ayuda",
            "🚪 Salir"
        ]

        accion = selector(opciones=opciones_principales, titulo="¿Qué deseas hacer?")

        if accion is None or "🚪 Salir" in accion:
            break

        if "ℹ️  Información y ayuda" in accion:
            show_help_info()
            continue

        if "🎵 Descarga rápida de audio" in accion:
            process_quick_audio_download()
            continue

        clear_screen()
        show_banner()

        urls = []
        is_playlist_mode = False

        if "🎬 Descarga por lotes" in accion:
            urls = process_batch_download()
            if not urls:
                continue

        elif "📋 Descargar playlist" in accion:
            urls = process_playlist_download()
            if not urls:
                continue
            is_playlist_mode = True
            # Forzar que todas las URLs se traten como playlists en este modo
            for i, url in enumerate(urls):
                # Si la URL tiene parámetro list, forzar que se trate como playlist completa
                if 'list=' in url:
                    print(f"🔄 Forzando modo playlist para: {url[:50]}...")
                    # No modificar la URL, solo cambiar el comportamiento
        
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
            batch_download_videos(urls, options, force_playlist_mode=is_playlist_mode)
        except KeyboardInterrupt:
            print("\n🛑 Descarga cancelada por el usuario")
        
        input("\nPresiona Enter para continuar...")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        clear_screen()
        print("\n👋 ¡Hasta pronto!")
