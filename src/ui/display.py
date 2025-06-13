"""
Utilidades de visualización para la interfaz de usuario
"""

import os

try:
    from config.settings import APP_NAME
except ImportError:
    from ..config.settings import APP_NAME


def clear_screen():
    """Limpia la pantalla de la consola"""
    os.system('cls' if os.name == 'nt' else 'clear')


def show_banner():
    """Muestra el banner de la aplicación"""
    banner = f"""
╭──────────────────────────────────────────────────╮
│                                                  │
│            {APP_NAME:<30}             │
│                                                  │
╰──────────────────────────────────────────────────╯
    """
    print(banner)


def print_separator(length: int = 60, char: str = "─"):
    """
    Imprime una línea separadora
    
    Args:
        length: Longitud de la línea
        char: Carácter a usar para la línea
    """
    print(char * length)


def print_status(message: str, status_type: str = "info"):
    """
    Imprime un mensaje con un icono de estado
    
    Args:
        message: Mensaje a mostrar
        status_type: Tipo de estado (info, success, error, warning)
    """
    icons = {
        "info": "ℹ️",
        "success": "✅",
        "error": "❌",
        "warning": "⚠️",
        "download": "📥",
        "video": "🎬",
        "playlist": "📋",
        "audio": "🎵"
    }
    
    icon = icons.get(status_type, "•")
    print(f"{icon} {message}")


def print_progress_header(current: int, total: int, title: str = ""):
    """
    Imprime un encabezado de progreso
    
    Args:
        current: Número actual
        total: Total de elementos
        title: Título opcional
    """
    print(f"\n{'='*60}")
    if title:
        print(f"🎬 {title}")
    print(f"📊 PROGRESO: {current}/{total}")
    print_separator()


def format_time(seconds: float) -> str:
    """
    Formatea tiempo en segundos a formato legible
    
    Args:
        seconds: Tiempo en segundos
        
    Returns:
        Tiempo formateado como string
    """
    if seconds < 60:
        return f"{seconds:.1f} segundos"
    elif seconds < 3600:
        minutes = seconds / 60
        return f"{minutes:.1f} minutos"
    else:
        hours = seconds / 3600
        return f"{hours:.1f} horas"
