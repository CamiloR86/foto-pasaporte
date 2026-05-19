from PIL import Image
from constants import (
    SHEET_SIZE_PX,
    PHOTOS_PER_SHEET,
    PHOTO_WIDTH_PX,
    PHOTO_HEIGHT_PX,
    SHEET_MARGIN_PX,
    BACKGROUND_COLOR,
)


def construir_hoja(foto: Image.Image, formato: str) -> Image.Image:
    if formato not in SHEET_SIZE_PX:
        raise ValueError(f"Formato no válido: '{formato}'. Use '4x6' o '6x8'.")

    sheet_w, sheet_h = SHEET_SIZE_PX[formato]
    n = PHOTOS_PER_SHEET[formato]
    # '4x6' → 1 columna, 2 filas; '6x8' → 2 columnas, 2 filas
    cols = 1 if n == 2 else 2
    rows = n // cols

    total_w = cols * PHOTO_WIDTH_PX + (cols - 1) * SHEET_MARGIN_PX
    total_h = rows * PHOTO_HEIGHT_PX + (rows - 1) * SHEET_MARGIN_PX
    x_start = (sheet_w - total_w) // 2
    y_start = (sheet_h - total_h) // 2

    hoja = Image.new("RGB", (sheet_w, sheet_h), BACKGROUND_COLOR)
    foto_resized = foto.resize((PHOTO_WIDTH_PX, PHOTO_HEIGHT_PX), Image.LANCZOS)

    for row in range(rows):
        for col in range(cols):
            x = x_start + col * (PHOTO_WIDTH_PX + SHEET_MARGIN_PX)
            y = y_start + row * (PHOTO_HEIGHT_PX + SHEET_MARGIN_PX)
            hoja.paste(foto_resized, (x, y))

    return hoja
