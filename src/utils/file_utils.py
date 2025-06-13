"""
Utilidades para manejo de archivos y directorios
"""

import os
from typing import List, Optional

try:
    from ui.menu_selector import selector
    from ui.display import print_separator
except ImportError:
    from ..ui.menu_selector import selector
    from ..ui.display import print_separator


def select_download_directory() -> Optional[str]:
    """
    Permite al usuario seleccionar el directorio de descarga

    Returns:
        Ruta del directorio seleccionado o None si se canceló
    """
    current_dir = os.getcwd()
    downloads_dir = os.path.expanduser("~/Downloads")

    print("\n📂 SELECCIÓN DE DIRECTORIO DE DESCARGA:")
    print(f"   📁 Actual: {current_dir}")
    print(f"   📥 Downloads: {downloads_dir}")
    print("   🗂️  Personalizado: Especifica tu propia ruta")
    print()

    # Verificar si Downloads existe
    downloads_exists = os.path.exists(downloads_dir)
    downloads_text = f"📥 Downloads ({downloads_dir})"
    if not downloads_exists:
        downloads_text += " ⚠️ (no existe)"

    opciones_directorio = [
        f"📁 Directorio actual ({current_dir})",
        downloads_text,
        "🗂️  Elegir otra ubicación",
        "🔙 Volver"
    ]

    dir_opcion = selector(opciones=opciones_directorio, titulo="¿Dónde guardar las descargas?")

    if dir_opcion is None or "🔙 Volver" in dir_opcion:
        return None

    if "📁 Directorio actual" in dir_opcion:
        print(f"\n✅ Usando directorio actual: {current_dir}")
        return current_dir
    elif "📥 Downloads" in dir_opcion:
        if downloads_exists:
            print(f"\n✅ Usando directorio Downloads: {downloads_dir}")
            return downloads_dir
        else:
            print(f"\n⚠️  El directorio Downloads no existe, creándolo...")
            try:
                os.makedirs(downloads_dir, exist_ok=True)
                print(f"✅ Directorio creado: {downloads_dir}")
                return downloads_dir
            except Exception as e:
                print(f"❌ Error al crear directorio: {e}")
                print(f"Usando directorio actual: {current_dir}")
                return current_dir
    elif "🗂️  Elegir otra" in dir_opcion:
        print("\n🗂️  DIRECTORIO PERSONALIZADO:")
        print("   Introduce la ruta completa del directorio donde guardar las descargas")
        print("   Ejemplos:")
        print("   • /home/usuario/Videos")
        print("   • C:\\Users\\Usuario\\Videos")
        print("   • ~/Documentos/YouTube")
        print()

        nuevo_dir = input("📂 Ruta del directorio: ").strip()
        if nuevo_dir:
            # Expandir ~ si está presente
            nuevo_dir = os.path.expanduser(nuevo_dir)

            if os.path.isdir(nuevo_dir):
                print(f"\n✅ Directorio válido: {nuevo_dir}")
                return nuevo_dir
            else:
                print(f"\n⚠️  El directorio no existe. ¿Crearlo? (s/N): ", end="")
                crear = input().strip().lower()
                if crear in ['s', 'si', 'sí', 'y', 'yes']:
                    try:
                        os.makedirs(nuevo_dir, exist_ok=True)
                        print(f"✅ Directorio creado: {nuevo_dir}")
                        return nuevo_dir
                    except Exception as e:
                        print(f"❌ Error al crear directorio: {e}")
                        print(f"Usando directorio actual: {current_dir}")
                        return current_dir
                else:
                    print(f"Usando directorio actual: {current_dir}")
                    return current_dir
        else:
            print(f"\n⚠️  Ruta vacía, usando directorio actual: {current_dir}")
            return current_dir

    return current_dir


def collect_urls() -> List[str]:
    """
    Recopila URLs del usuario hasta que ingrese una línea vacía

    Returns:
        Lista de URLs ingresadas
    """
    urls = []
    print("\n📝 INTRODUCIR URLs:")
    print("   • Pega las URLs de YouTube una por línea")
    print("   • Presiona Enter sin escribir nada para terminar")
    print("   • Puedes usar Ctrl+C para cancelar")
    print()
    print("💡 TIPOS DE URL VÁLIDAS:")
    print("   • https://www.youtube.com/watch?v=VIDEO_ID")
    print("   • https://youtu.be/VIDEO_ID")
    print("   • https://www.youtube.com/playlist?list=PLAYLIST_ID")
    print_separator()

    counter = 1
    while True:
        try:
            url = input(f"🔗 URL {counter}: ").strip()
            if not url:
                break

            # Validación básica de URL
            if not url.startswith(('http://', 'https://')):
                print("   ⚠️  La URL debe comenzar con http:// o https://")
                continue

            if 'youtube.com' not in url and 'youtu.be' not in url:
                print("   ⚠️  Solo se admiten URLs de YouTube")
                continue

            urls.append(url)
            print(f"   ✅ URL {counter} agregada")
            counter += 1

        except KeyboardInterrupt:
            print("\n\n🛑 Entrada cancelada por el usuario")
            return []
        except Exception as e:
            print(f"   ❌ Error: {e}")
            continue

    if urls:
        print(f"\n✅ Total de URLs recopiladas: {len(urls)}")
    else:
        print("\n⚠️  No se ingresaron URLs")

    return urls


def ensure_directory_exists(directory: str) -> bool:
    """
    Asegura que un directorio existe, creándolo si es necesario
    
    Args:
        directory: Ruta del directorio
        
    Returns:
        True si el directorio existe o se creó exitosamente
    """
    try:
        if not os.path.exists(directory):
            os.makedirs(directory, exist_ok=True)
        return True
    except Exception as e:
        print(f"❌ Error al crear directorio {directory}: {e}")
        return False


def get_safe_filename(filename: str) -> str:
    """
    Convierte un nombre de archivo a uno seguro para el sistema de archivos
    
    Args:
        filename: Nombre de archivo original
        
    Returns:
        Nombre de archivo seguro
    """
    # Caracteres no permitidos en nombres de archivo
    invalid_chars = '<>:"/\\|?*'
    
    safe_filename = filename
    for char in invalid_chars:
        safe_filename = safe_filename.replace(char, '_')
    
    # Limitar longitud
    if len(safe_filename) > 200:
        safe_filename = safe_filename[:200]
    
    return safe_filename.strip()
