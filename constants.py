from pathlib import Path

# --- Rutas base ---
BASE_DIR = Path(__file__).parent
LOGS_DIR = BASE_DIR / "logs"
SAVED_PHOTOS_DIR = BASE_DIR / "saved_photos"
CONFIG_FILE = BASE_DIR / "config.ini"
ASSETS_DIR = BASE_DIR / "assets"

# --- Foto de pasaporte US (2x2" a 300 DPI) ---
PHOTO_DPI = 300
PHOTO_WIDTH_PX = 600    # 2.0" * 300
PHOTO_HEIGHT_PX = 600   # 2.0" * 300
BACKGROUND_COLOR = (255, 255, 255)  # blanco puro RGB

# --- Formatos de hoja soportados (ancho x alto en pulgadas) ---
SHEET_FORMATS = {
    "4x6": (4.0, 6.0),
    "6x8": (6.0, 8.0),
}

# Número de fotos que se imprimen por hoja según formato
PHOTOS_PER_SHEET = {
    "4x6": 2,
    "6x8": 4,
}

# Tamaño en píxeles de cada hoja a 300 DPI
SHEET_SIZE_PX = {
    "4x6": (1200, 1800),   # 4"*300 x 6"*300
    "6x8": (1800, 2400),   # 6"*300 x 8"*300
}

# Margen interno entre fotos en la hoja (px)
SHEET_MARGIN_PX = 0

# --- Impresoras DNP soportadas ---
DNP_PRINTERS = [
    "DNP DS RX1 HS",
    "DNP DS40",
]

# --- Ajustes de edición ---
BRIGHTNESS_DEFAULT = 1.0   # 1.0 = sin cambio
BRIGHTNESS_MIN = 0.5
BRIGHTNESS_MAX = 2.0

CONTRAST_DEFAULT = 1.0
CONTRAST_MIN = 0.5
CONTRAST_MAX = 2.0

# Paso de desplazamiento manual con flechas (px)
ARROW_STEP_PX = 5

# Límites de zoom manual
ZOOM_MIN = 0.5
ZOOM_MAX = 3.0
ZOOM_STEP = 0.1

# --- Log de impresiones ---
LOG_FILE = LOGS_DIR / "impresiones.log"
LOG_DATE_FORMAT = "%Y-%m-%d %H:%M:%S"
