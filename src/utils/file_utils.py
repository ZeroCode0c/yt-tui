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
    
    opciones_directorio = [
        f"1. Directorio actual ({current_dir})",
        f"2. Downloads ({downloads_dir})",
        "3. Elegir otra ubicación",
        "4. Volver"
    ]
    
    dir_opcion = selector(opciones=opciones_directorio, titulo="Directorio de Descarga")
    
    if dir_opcion is None or "4. Volver" in dir_opcion:
        return None
        
    if "1. Directorio actual" in dir_opcion:
        return current_dir
    elif "2. Downloads" in dir_opcion:
        return downloads_dir
    elif "3. Elegir otra" in dir_opcion:
        nuevo_dir = input("\nIntroduce la ruta completa del directorio: ").strip()
        if nuevo_dir and os.path.isdir(nuevo_dir):
            return nuevo_dir
        else:
            print(f"\n❌ Directorio no válido, usando directorio actual: {current_dir}")
            return current_dir
    
    return current_dir


def collect_urls() -> List[str]:
    """
    Recopila URLs del usuario hasta que ingrese una línea vacía
    
    Returns:
        Lista de URLs ingresadas
    """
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
