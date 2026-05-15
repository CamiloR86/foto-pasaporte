import configparser
from constants import CONFIG_FILE, SHEET_FORMATS

DEFAULT_FORMAT = "4x6"


def cargar_config() -> str:
    config = configparser.ConfigParser()
    config.read(CONFIG_FILE, encoding="utf-8")

    formato = config.get("hoja", "formato_hoja", fallback=DEFAULT_FORMAT).strip()

    return formato if formato in SHEET_FORMATS else DEFAULT_FORMAT
