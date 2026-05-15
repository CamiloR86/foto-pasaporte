from PIL import Image, ImageEnhance

from constants import (
    ARROW_STEP_PX,
    BACKGROUND_COLOR,
    BRIGHTNESS_MAX,
    BRIGHTNESS_MIN,
    CONTRAST_MAX,
    CONTRAST_MIN,
    ZOOM_MAX,
    ZOOM_MIN,
)


class ImageProcessor:
    def __init__(self, imagen: Image.Image) -> None:
        self._original = imagen.copy()
        self._zoom_level: float = 1.0
        self._offset_x: int = 0
        self._offset_y: int = 0
        self._brillo: float = 1.0
        self._contraste: float = 1.0
        self._imagen = self._original.copy()

    def mover(self, dx: int, dy: int) -> None:
        self._offset_x += dx
        self._offset_y += dy
        self._aplicar()

    def zoom(self, factor: float) -> None:
        self._zoom_level = max(ZOOM_MIN, min(ZOOM_MAX, factor))
        self._aplicar()

    def ajustar_brillo(self, valor: float) -> None:
        self._brillo = max(BRIGHTNESS_MIN, min(BRIGHTNESS_MAX, valor))
        self._aplicar()

    def ajustar_contraste(self, valor: float) -> None:
        self._contraste = max(CONTRAST_MIN, min(CONTRAST_MAX, valor))
        self._aplicar()

    def get_imagen(self) -> Image.Image:
        return self._imagen.copy()

    def reset(self) -> None:
        self._zoom_level = 1.0
        self._offset_x = 0
        self._offset_y = 0
        self._brillo = 1.0
        self._contraste = 1.0
        self._imagen = self._original.copy()

    def _aplicar(self) -> None:
        w, h = self._original.size

        # Zoom: redimensiona desde el original y centra en el canvas
        zw = max(1, int(w * self._zoom_level))
        zh = max(1, int(h * self._zoom_level))
        redim = self._original.resize((zw, zh), Image.LANCZOS)

        canvas = Image.new("RGB", (w, h), BACKGROUND_COLOR)
        canvas.paste(redim, ((w - zw) // 2, (h - zh) // 2))

        # Desplazamiento acumulado en unidades de ARROW_STEP_PX
        sx = self._offset_x * ARROW_STEP_PX
        sy = self._offset_y * ARROW_STEP_PX
        if sx or sy:
            desplazado = Image.new("RGB", (w, h), BACKGROUND_COLOR)
            desplazado.paste(canvas, (sx, sy))
            canvas = desplazado

        canvas = ImageEnhance.Brightness(canvas).enhance(self._brillo)
        canvas = ImageEnhance.Contrast(canvas).enhance(self._contraste)

        self._imagen = canvas
