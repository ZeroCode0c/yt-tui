# yt-tui

[English](README.md) · **Español**

[![ci](https://github.com/ZeroCode0c/yt-tui/actions/workflows/ci.yml/badge.svg)](https://github.com/ZeroCode0c/yt-tui/actions/workflows/ci.yml)
![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue)
![Linux · macOS · Windows](https://img.shields.io/badge/platform-linux%20%C2%B7%20macos%20%C2%B7%20windows-lightgrey)
[![MIT](https://img.shields.io/badge/license-MIT-green)](LICENSE)

Una interfaz interactiva de terminal para [yt-dlp](https://github.com/yt-dlp/yt-dlp).
Descarga videos de YouTube, playlists completas, audio MP3 y subtítulos desde menús
manejados con el teclado, con una barra de progreso en vivo para cada descarga.

## Características

- **Descargas por lotes**: pega varias URLs de videos y playlists a la vez; cada una se
  procesa según su tipo.
- **Playlists**: descarga una playlist completa o solo algunos elementos (`1-10`,
  `5,8,12`, `1:10:2`, …).
- **Formatos**: video en la mejor calidad o en una resolución concreta, audio MP3,
  subtítulos incrustados o separados, o solo subtítulos.
- **Descargas simultáneas**: hasta 8 descargas en paralelo, cada una con su propia barra
  de progreso.
- **Cookies del navegador**: reutiliza tu sesión del navegador para descargar contenido
  con restricción de edad o exclusivo para miembros y evitar los errores de "confirma
  que no eres un bot".
- **Internacionalizado**: interfaz disponible en inglés y español, según el idioma del
  sistema (GNU gettext).

## Cómo se ve

<table>
<tr>
<td width="50%"><img src="docs/img/es/menu.png" alt="Menú principal de yt-tui"/></td>
<td width="50%"><img src="docs/img/es/urls.png" alt="Pegando URLs para descargar"/></td>
</tr>
<tr>
<td><b>Menú principal.</b> Flechas y Enter; las cookies y las descargas simultáneas se cambian aquí mismo.</td>
<td><b>Varias URLs a la vez.</b> Pega una por línea: se pueden mezclar videos, Shorts y playlists.</td>
</tr>
</table>

<sub>Capturas del programa real; se regeneran con <code>python3 docs/screenshots.py</code> (necesita tmux y Chromium).</sub>

## Requisitos

- Python 3.10 o superior
- [FFmpeg](https://ffmpeg.org/) en el `PATH`, para unir las pistas de video y audio y
  convertir el audio a MP3
- Recomendado: un entorno de JavaScript como [Deno](https://deno.com/), que yt-dlp usa
  para acceder a todos los formatos de YouTube (consulta la
  [wiki de yt-dlp](https://github.com/yt-dlp/yt-dlp/wiki/EJS))

## Instalación

Con [pipx](https://pipx.pypa.io/) (recomendado):

```sh
pipx install git+https://github.com/ZeroCode0c/yt-tui.git
```

O desde un clon local:

```sh
git clone https://github.com/ZeroCode0c/yt-tui.git
cd yt-tui
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install .
```

Con Nix (flake; incluye FFmpeg): `nix run github:ZeroCode0c/yt-tui`, o añade
`inputs.yt-tui.url = "github:ZeroCode0c/yt-tui"` e instala
`yt-tui.packages.${system}.default`.

## Uso

```sh
yt-tui                # inicia la interfaz interactiva
yt-tui --lang es      # fuerza un idioma
yt-tui --version
```

También puedes ejecutarlo como módulo: `python -m yt_tui`.

| Tecla          | Acción                |
| -------------- | --------------------- |
| `↑` `↓` / `k` `j` | Moverse           |
| `Inicio` / `Fin` | Primera / última opción |
| `Enter`        | Seleccionar           |
| `Esc` / `q`    | Volver                |
| `Ctrl+C`       | Cancelar la operación o descarga en curso |

### URLs admitidas

```text
https://www.youtube.com/watch?v=VIDEO_ID
https://youtu.be/VIDEO_ID
https://www.youtube.com/shorts/VIDEO_ID
https://www.youtube.com/playlist?list=PLAYLIST_ID
https://www.youtube.com/watch?v=VIDEO_ID&list=PLAYLIST_ID
```

Una URL de un video que pertenece a una playlist descarga solo ese video, salvo que uses
la opción **Descargar una playlist**.

## Idioma

El idioma de la interfaz se toma de las variables de entorno estándar de locale
(`LANGUAGE`, `LC_ALL`, `LC_MESSAGES`, `LANG`); si no hay traducción disponible se usa
el inglés. Puedes forzarlo con `--lang`:

```sh
LANGUAGE=es yt-tui
yt-tui --lang en
```

¿Quieres añadir un idioma? Consulta [CONTRIBUTING.md](CONTRIBUTING.md#translations).

## Desarrollo

```sh
python -m venv .venv && source .venv/bin/activate
make install     # instalación editable con dependencias de desarrollo
make check       # ruff + pytest
```

## Aviso legal

Esta herramienta es una interfaz para yt-dlp. Descarga solo contenido que tengas derecho
a descargar y respeta los Términos de Servicio de YouTube y los derechos de autor de los
creadores.

## Licencia

[MIT](LICENSE)
