import configparser
from constants import CONFIG_FILE, SHEET_FORMATS


def cargar_formato_hoja() -> str:
    """Lee config.ini y retorna el formato de hoja configurado."""
    config = configparser.ConfigParser()
    config.read(CONFIG_FILE, encoding="utf-8")

    formato = config.get("hoja", "formato_hoja", fallback="4x6").strip()

    if formato not in SHEET_FORMATS:
        raise ValueError(
            f"formato_hoja '{formato}' en config.ini no es válido. "
            f"Use: {list(SHEET_FORMATS.keys())}"
        )
    return formato
