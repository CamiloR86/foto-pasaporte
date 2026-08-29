"""Cargador de configuración desde config.ini"""

from configparser import ConfigParser
from pathlib import Path
from constants import CONFIG_FILE, SHEET_FORMATS


def cargar_config() -> dict:
    """Carga configuración desde config.ini"""
    config = ConfigParser()
    
    if not CONFIG_FILE.exists():
        # Crear config.ini por defecto
        config["hoja"] = {"formato_hoja": "4x6"}
        CONFIG_FILE.parent.mkdir(parents=True, exist_ok=True)
        with open(CONFIG_FILE, "w") as f:
            config.write(f)
    
    config.read(CONFIG_FILE)
    
    formato = config.get("hoja", "formato_hoja", fallback="4x6")
    
    if formato not in SHEET_FORMATS:
        raise ValueError(f"Formato inválido en config.ini: '{formato}'. Use '4x6' o '6x8'.")
    
    return {
        "formato_hoja": formato,
        "ancho": SHEET_FORMATS[formato][0],
        "alto": SHEET_FORMATS[formato][1],
    }


def guardar_config(formato_hoja: str) -> None:
    """Guarda el formato de hoja en config.ini"""
    if formato_hoja not in SHEET_FORMATS:
        raise ValueError(f"Formato inválido: '{formato_hoja}'. Use '4x6' o '6x8'.")
    
    config = ConfigParser()
    config["hoja"] = {"formato_hoja": formato_hoja}
    
    CONFIG_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(CONFIG_FILE, "w") as f:
        config.write(f)
