import logging
from datetime import datetime
from pathlib import Path

from constants import LOG_FILE, LOG_DATE_FORMAT


def _get_logger() -> logging.Logger:
    logger = logging.getLogger("impresiones")
    if logger.handlers:
        return logger

    LOG_FILE.parent.mkdir(parents=True, exist_ok=True)

    handler = logging.FileHandler(LOG_FILE, encoding="utf-8")
    handler.setFormatter(logging.Formatter("%(message)s"))
    logger.addHandler(handler)
    logger.setLevel(logging.INFO)
    return logger


def registrar_impresion(nombre_archivo: str, formato_hoja: str, num_copias: int = 1) -> None:
    """Registra una impresión exitosa en el log local."""
    timestamp = datetime.now().strftime(LOG_DATE_FORMAT)
    linea = f"{timestamp} | OK | {formato_hoja} | copias={num_copias} | {nombre_archivo}"
    _get_logger().info(linea)


def registrar_fallo(nombre_archivo: str, motivo: str) -> None:
    """Registra un intento de impresión fallido."""
    timestamp = datetime.now().strftime(LOG_DATE_FORMAT)
    linea = f"{timestamp} | FALLO | {motivo} | {nombre_archivo}"
    _get_logger().info(linea)
