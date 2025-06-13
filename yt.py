#!/home/spaceinvaders/WS/concepts/descargar_multimedia/.venv/bin/python

"""
Archivo de compatibilidad hacia atrás para yt.py
Este archivo mantiene la compatibilidad con el script original.
La nueva implementación modular está en src/
"""

import sys
import os

# Agregar directorio src al path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

try:
    from main import main

    if __name__ == "__main__":
        main()
except ImportError as e:
    print(f"❌ Error al importar módulos: {e}")
    print("Asegúrate de que la estructura de directorios src/ esté presente.")
    sys.exit(1)
except KeyboardInterrupt:
    print("\n👋 ¡Hasta pronto!")
    sys.exit(0)