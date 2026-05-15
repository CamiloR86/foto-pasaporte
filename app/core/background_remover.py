from pathlib import Path

from PIL import Image, UnidentifiedImageError
from rembg import remove

from constants import BACKGROUND_COLOR, PHOTO_HEIGHT_PX, PHOTO_WIDTH_PX


def remover_fondo(imagen_path: Path) -> Image.Image:
    if not imagen_path.exists():
        raise FileNotFoundError(f"No se encontró el archivo: {imagen_path}")

    try:
        original = Image.open(imagen_path)
        original.verify()
    except UnidentifiedImageError:
        raise ValueError(f"El archivo no es una imagen válida: {imagen_path}")
    except Exception as exc:
        raise ValueError(f"No se pudo leer la imagen: {imagen_path}. Detalle: {exc}")

    try:
        original = Image.open(imagen_path)
        sin_fondo: Image.Image = remove(original)
    except Exception as exc:
        raise RuntimeError(f"rembg no pudo procesar la imagen: {exc}")

    fondo = Image.new("RGB", sin_fondo.size, BACKGROUND_COLOR)
    if sin_fondo.mode == "RGBA":
        fondo.paste(sin_fondo, mask=sin_fondo.split()[3])
    else:
        fondo.paste(sin_fondo)

    resultado = fondo.resize(
        (PHOTO_WIDTH_PX, PHOTO_HEIGHT_PX), Image.LANCZOS
    )
    return resultado
