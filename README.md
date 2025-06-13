# 🎬 Descargador de Multimedia

Un descargador modular y avanzado de videos de YouTube con interfaz de texto interactiva, construido con una arquitectura modular y limpia. Desarrollado en Python con soporte completo para playlists, múltiples formatos y una experiencia de usuario mejorada.

## ✨ Características Principales

### 🎯 Funcionalidades de Descarga
- 🎬 **Descarga de videos individuales y por lotes**
- 📋 **Soporte completo para playlists de YouTube** (corregido y optimizado)
- 🎵 **Extracción de audio en formato MP3 de alta calidad**
- 📝 **Descarga de subtítulos** (incrustados o como archivos separados)
- 🎯 **Selección inteligente de calidad de video**
- 🌐 **Soporte para múltiples idiomas de subtítulos** (Español, Inglés)

### 🖥️ Interfaz de Usuario
- 🎨 **Interfaz de texto interactiva con emojis**
- 📱 **Navegación intuitiva con teclado**
- 🔍 **Validación automática de URLs**
- 📊 **Información detallada de progreso en tiempo real**
- 🎛️ **Menús contextuales y opciones claras**

### 🏗️ Arquitectura
- 🔄 **Arquitectura modular y extensible**
- 📁 **Selección flexible de directorio de descarga**
- 🛡️ **Manejo robusto de errores**
- ⚡ **Descarga rápida de audio (modo express)**
- 📚 **Sistema de ayuda integrado**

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

## 🚀 Inicio Rápido

### Instalación de Dependencias

```bash
# Instalar dependencias
pip install -r requirements.txt

# Verificar que yt-dlp esté instalado
yt-dlp --version
```

### Ejecución

```bash
# Método recomendado - usando el archivo principal
python src/main.py

# Usando el archivo de compatibilidad
python yt.py

# Si instalaste como paquete
descargador-multimedia
```

## 📋 Opciones Disponibles

### 🎬 Modos de Descarga

1. **📦 Descarga por lotes (múltiples videos)**
   - Permite descargar múltiples videos ingresando sus URLs
   - Soporte para mezcla de videos individuales y playlists
   - Análisis automático del tipo de URL
   - Confirmación antes de proceder

2. **📋 Descarga de playlist completa**
   - Descarga todos los videos de una playlist de YouTube
   - Soporte para rangos específicos (ej: videos 1-10)
   - Manejo robusto de errores por video
   - Validación automática de URLs de playlist

3. **🎵 Descarga rápida de audio (MP3)**
   - Extracción directa de audio en alta calidad
   - Proceso optimizado y más rápido
   - Ideal para música y podcasts

### 🎯 Formatos Disponibles

- **📹 Video completo** - Mejor calidad disponible con selección manual
- **🎵 Solo audio (MP3)** - Extracción de audio en alta calidad
- **📝 Video con subtítulos incrustados** - Subtítulos integrados en el video
- **📄 Video y subtítulos por separado** - Archivos de video y subtítulos independientes
- **📋 Solo subtítulos** - Descarga únicamente los archivos de subtítulos

### 🔗 URLs Soportadas

| Tipo | Formato | Descripción |
|------|---------|-------------|
| 🎬 **Video Individual** | `https://www.youtube.com/watch?v=VIDEO_ID` | Descarga un solo video |
| 🎬 **Video de Playlist** | `https://www.youtube.com/watch?v=VIDEO_ID&list=PLAYLIST_ID` | Video específico (puede tratarse como playlist) |
| 📋 **Playlist Completa** | `https://www.youtube.com/playlist?list=PLAYLIST_ID` | Todos los videos de la playlist |
| 🔗 **URL Corta** | `https://youtu.be/VIDEO_ID` | Formato corto de YouTube |

### 🎮 Guía de Uso Paso a Paso

1. **🚀 Ejecutar la aplicación**
   ```bash
   python src/main.py
   ```

2. **📋 Seleccionar modo de descarga**
   - Usar las flechas ↑/↓ para navegar
   - Presionar Enter para seleccionar
   - Presionar Esc para cancelar

3. **🔗 Introducir URLs**
   - Pegar las URLs una por línea
   - Línea vacía para terminar
   - Validación automática de URLs

4. **🎯 Elegir formato**
   - Seleccionar calidad de video
   - Opciones de audio y subtítulos
   - Configuración de playlist (si aplica)

5. **📁 Seleccionar directorio**
   - Directorio actual
   - Carpeta Downloads
   - Ubicación personalizada

6. **⏬ Iniciar descarga**
   - Progreso en tiempo real
   - Manejo automático de errores
   - Resumen final

## 🏗️ Arquitectura Modular

### 📦 Módulos Principales

| Módulo | Responsabilidad | Componentes Clave |
|--------|-----------------|-------------------|
| **🖥️ `ui/`** | Interfaz de usuario | `menu_selector.py`, `display.py` |
| **⚙️ `core/`** | Lógica de negocio | `downloader.py`, `url_analyzer.py`, `format_handler.py` |
| **🔧 `utils/`** | Utilidades auxiliares | `file_utils.py`, `video_info.py` |
| **⚙️ `config/`** | Configuración | `settings.py` |

### 🎯 Beneficios de la Arquitectura

- ✅ **Separación de responsabilidades**: Cada módulo tiene una función específica
- 🔧 **Facilidad de mantenimiento**: Código organizado y fácil de modificar
- 🚀 **Extensibilidad**: Fácil agregar nuevas funcionalidades
- ♻️ **Reutilización**: Componentes reutilizables entre diferentes partes
- 🧪 **Testabilidad**: Módulos independientes fáciles de probar
- 📚 **Documentación clara**: Cada módulo está bien documentado

### 🔄 Flujo de Datos

```
Usuario → UI (menu_selector) → Core (url_analyzer) → Core (format_handler)
    ↓
Utils (file_utils) → Core (downloader) → Utils (video_info) → Resultado
```

## 📦 Dependencias

| Dependencia | Versión | Propósito |
|-------------|---------|-----------|
| **yt-dlp** | >=2023.7.6 | Motor principal de descarga de videos |
| **textual** | >=0.29.0 | Framework para interfaces de texto interactivas |
| **rich** | >=13.0.0 | Biblioteca para texto enriquecido en terminal |

## 🖥️ Compatibilidad

| Aspecto | Soporte |
|---------|---------|
| **Python** | 3.8+ (recomendado 3.9+) |
| **Sistemas Operativos** | Windows, macOS, Linux |
| **Terminales** | Cualquier terminal que soporte ANSI |
| **Resoluciones** | Adaptable a diferentes tamaños de terminal |

## 🔧 Características Técnicas

### ⚡ Optimizaciones
- **Descarga paralela** de fragmentos cuando es posible
- **Validación previa** de URLs para evitar errores
- **Manejo inteligente** de playlists vs videos individuales
- **Caché de metadatos** para mejorar rendimiento
- **Reintentos automáticos** en caso de fallos temporales

### 🛡️ Seguridad y Robustez
- **Validación estricta** de URLs de YouTube
- **Manejo de errores** por video sin afectar el resto
- **Limpieza automática** de nombres de archivo
- **Verificación de espacio** en disco antes de descargar
- **Logs detallados** para debugging

## Contribución

1. Fork el proyecto
2. Crea una rama para tu feature (`git checkout -b feature/nueva-funcionalidad`)
3. Commit tus cambios (`git commit -am 'Agrega nueva funcionalidad'`)
4. Push a la rama (`git push origin feature/nueva-funcionalidad`)
5. Crea un Pull Request

## Licencia

Este proyecto está bajo la Licencia MIT. Ver el archivo `LICENSE` para más detalles.

## 🔄 Changelog

### v2.1.0 (Actual)
- 🔧 **CORRECCIÓN CRÍTICA**: Arreglado problema de descarga de playlists
- 🎨 **Interfaz mejorada**: Navegación más intuitiva con emojis
- 🚀 **Descarga rápida**: Modo express para audio MP3
- 📚 **Sistema de ayuda**: Información contextual integrada
- 🛡️ **Validación mejorada**: Verificación automática de URLs
- 📊 **Progreso detallado**: Información en tiempo real de descargas
- 🎯 **Opciones de playlist**: Soporte para rangos específicos
- 🌐 **Subtítulos mejorados**: Mejor manejo de idiomas múltiples

### v2.0.0
- ✨ **Reestructuración completa** a arquitectura modular
- 🎨 **Mejora en la interfaz** de usuario
- 🔧 **Separación de responsabilidades** por módulos
- 📦 **Configuración de paquete** Python
- 🐛 **Corrección de bugs** varios
- 📚 **Documentación mejorada** y completa

### v1.0.0
- 🎉 **Versión inicial** monolítica
- 🎬 **Descarga básica** de videos
- 📋 **Soporte inicial** para playlists
- 🎵 **Extracción básica** de audio

## 🚨 Problemas Conocidos y Soluciones

### ❌ Problemas Resueltos
- **Playlists que solo descargaban el primer video** → ✅ Corregido en v2.1.0
- **URLs de playlist mal interpretadas** → ✅ Mejorado análisis de URLs
- **Interfaz poco intuitiva** → ✅ Rediseño completo con emojis

### ⚠️ Limitaciones Actuales
- Dependiente de la disponibilidad de yt-dlp
- Algunos videos pueden tener restricciones geográficas
- La velocidad depende de la conexión a internet
