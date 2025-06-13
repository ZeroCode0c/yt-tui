"""
Setup script para el descargador de multimedia
"""

from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

with open("requirements.txt", "r", encoding="utf-8") as fh:
    requirements = [line.strip() for line in fh if line.strip() and not line.startswith("#")]

setup(
    name="descargador-multimedia",
    version="2.0.0",
    author="Tu Nombre",
    author_email="tu.email@ejemplo.com",
    description="Descargador modular de videos de YouTube con interfaz de texto",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/tuusuario/descargador-multimedia",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: End Users/Desktop",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Topic :: Multimedia :: Video",
        "Topic :: Internet :: WWW/HTTP",
    ],
    python_requires=">=3.8",
    install_requires=requirements,
    entry_points={
        "console_scripts": [
            "descargador-multimedia=src.main:main",
            "yt-downloader=src.main:main",
        ],
    },
    include_package_data=True,
    zip_safe=False,
)
