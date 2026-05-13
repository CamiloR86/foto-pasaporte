"""Remoción de fondo con rembg y reemplazo por blanco puro."""

from pathlib import Path

from PIL import Image, UnidentifiedImageError
from rembg import remove

from constants import BACKGROUND_COLOR


def remove_background(image_path: str | Path) -> Image.Image:
    """Elimina el fondo de una imagen y lo reemplaza por blanco puro.

    Args:
        image_path: Ruta al archivo de imagen JPG.

    Returns:
        Imagen resultante en modo RGB con fondo blanco.

    Raises:
        FileNotFoundError: Si el archivo no existe en la ruta indicada.
        ValueError: Si el archivo no es una imagen válida.
        RuntimeError: Si rembg falla durante el procesamiento.
    """
    path = Path(image_path)

    if not path.exists():
        raise FileNotFoundError(f"No se encontró el archivo: {path}")

    try:
        original = Image.open(path)
        original.verify()
    except UnidentifiedImageError:
        raise ValueError(f"El archivo no es una imagen válida: {path}")
    except Exception as exc:
        raise ValueError(f"No se pudo leer la imagen: {path}. Detalle: {exc}")

    try:
        original = Image.open(path)
        sin_fondo: Image.Image = remove(original)
    except Exception as exc:
        raise RuntimeError(f"rembg no pudo procesar la imagen: {exc}")

    fondo_blanco = Image.new("RGB", sin_fondo.size, BACKGROUND_COLOR)
    fondo_blanco.paste(sin_fondo, mask=sin_fondo.split()[3])

    return fondo_blanco
