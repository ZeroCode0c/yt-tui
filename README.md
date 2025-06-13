# Descargador de Multimedia

Un descargador modular de videos de YouTube con interfaz de texto interactiva, construido con una arquitectura modular y limpia.

## Características

- 🎬 **Descarga de videos individuales y por lotes**
- 📋 **Soporte para playlists completas**
- 🎵 **Extracción de audio en formato MP3**
- 📝 **Descarga de subtítulos (incrustados o separados)**
- 🎯 **Selección de calidad de video**
- 🖥️ **Interfaz de texto interactiva**
- 📁 **Selección flexible de directorio de descarga**
- 🔄 **Arquitectura modular y extensible**

## Estructura del Proyecto

```
descargar_multimedia/
├── src/
│   ├── __init__.py
│   ├── main.py                    # Punto de entrada principal
│   ├── ui/
│   │   ├── __init__.py
│   │   ├── menu_selector.py       # Selector de menú interactivo
│   │   └── display.py             # Utilidades de visualización
│   ├── core/
│   │   ├── __init__.py
│   │   ├── downloader.py          # Motor de descarga
│   │   ├── url_analyzer.py        # Análisis de URLs
│   │   └── format_handler.py      # Manejo de formatos
│   ├── utils/
│   │   ├── __init__.py
│   │   ├── file_utils.py          # Utilidades de archivos
│   │   └── video_info.py          # Información de videos
│   └── config/
│       ├── __init__.py
│       └── settings.py            # Configuración
├── requirements.txt               # Dependencias
├── setup.py                      # Configuración del paquete
├── README.md                     # Este archivo
└── yt.py                         # Archivo de compatibilidad
```

## Instalación

### Requisitos Previos

- Python 3.8 o superior
- pip (gestor de paquetes de Python)

### Instalación de Dependencias

```bash
pip install -r requirements.txt
```

### Instalación del Paquete

```bash
pip install -e .
```

## Uso

### Ejecución Directa

```bash
# Usando el archivo principal
python src/main.py

# Usando el archivo de compatibilidad
python yt.py

# Usando el comando instalado
descargador-multimedia
```

### Opciones Disponibles

1. **Descarga por lotes**: Permite descargar múltiples videos ingresando sus URLs
2. **Descarga de playlist**: Descarga todos los videos de una playlist de YouTube
3. **Formatos disponibles**:
   - Video completo (mejor calidad disponible)
   - Solo audio (MP3)
   - Video con subtítulos incrustados
   - Video y subtítulos por separado
   - Solo subtítulos

### Ejemplos de URLs Soportadas

- Videos individuales: `https://www.youtube.com/watch?v=VIDEO_ID`
- Videos de playlist: `https://www.youtube.com/watch?v=VIDEO_ID&list=PLAYLIST_ID`
- Playlists completas: `https://www.youtube.com/playlist?list=PLAYLIST_ID`
- URLs cortas: `https://youtu.be/VIDEO_ID`

## Arquitectura Modular

### Módulos Principales

- **`ui/`**: Interfaz de usuario y componentes de visualización
- **`core/`**: Lógica de negocio principal (descarga, análisis, formatos)
- **`utils/`**: Utilidades auxiliares (archivos, información de videos)
- **`config/`**: Configuración y constantes

### Beneficios de la Arquitectura

- **Separación de responsabilidades**: Cada módulo tiene una función específica
- **Facilidad de mantenimiento**: Código organizado y fácil de modificar
- **Extensibilidad**: Fácil agregar nuevas funcionalidades
- **Reutilización**: Componentes reutilizables entre diferentes partes
- **Testabilidad**: Módulos independientes fáciles de probar

## Dependencias

- **yt-dlp**: Motor de descarga de videos
- **textual**: Framework para interfaces de texto
- **rich**: Biblioteca para texto enriquecido en terminal

## Compatibilidad

- **Python**: 3.8+
- **Sistemas operativos**: Windows, macOS, Linux
- **Terminales**: Cualquier terminal que soporte ANSI

## Contribución

1. Fork el proyecto
2. Crea una rama para tu feature (`git checkout -b feature/nueva-funcionalidad`)
3. Commit tus cambios (`git commit -am 'Agrega nueva funcionalidad'`)
4. Push a la rama (`git push origin feature/nueva-funcionalidad`)
5. Crea un Pull Request

## Licencia

Este proyecto está bajo la Licencia MIT. Ver el archivo `LICENSE` para más detalles.

## Changelog

### v2.0.0
- ✨ Reestructuración completa a arquitectura modular
- 🎨 Mejora en la interfaz de usuario
- 🔧 Separación de responsabilidades
- 📦 Configuración de paquete Python
- 🐛 Corrección de bugs varios
- 📚 Documentación mejorada

### v1.0.0
- 🎉 Versión inicial monolítica
- 🎬 Descarga básica de videos
- 📋 Soporte para playlists
- 🎵 Extracción de audio
