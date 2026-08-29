"""Logger de impresiones exitosas"""

from datetime import datetime
from pathlib import Path
from constants import LOG_FILE, LOG_DATE_FORMAT


def registrar_impresion(
    archivo: str,
    formato: str,
    copias: int = 1,
    exitosa: bool = True,
    error: str = None
) -> None:
    """
    Registra una impresión en el log.
    
    Args:
        archivo: Nombre del archivo impreso
        formato: Formato de la hoja (4x6, 6x8)
        copias: Número de copias impresas
        exitosa: Si la impresión fue exitosa
        error: Mensaje de error si no fue exitosa
    """
    LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
    
    timestamp = datetime.now().strftime(LOG_DATE_FORMAT)
    
    if exitosa:
        linea = f"{timestamp} | OK    | {formato} | copias={copias} | {archivo}\n"
    else:
        linea = f"{timestamp} | FALLO | {error} | {archivo}\n"
    
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(linea)


def obtener_historial() -> list[dict]:
    """Obtiene el historial de impresiones"""
    if not LOG_FILE.exists():
        return []
    
    historial = []
    with open(LOG_FILE, "r", encoding="utf-8") as f:
        for linea in f:
            linea = linea.strip()
            if not linea:
                continue
            
            partes = linea.split(" | ")
            if len(partes) >= 4:
                historial.append({
                    "timestamp": partes[0],
                    "estado": partes[1],
                    "detalles": partes[2],
                    "archivo": partes[3] if len(partes) > 3 else "N/A"
                })
    
    return historial
