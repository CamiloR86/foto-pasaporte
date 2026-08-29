"""Lógica de impresión en impresoras DNP"""

import os
from pathlib import Path
from PIL import Image
import subprocess
from constants import DNP_PRINTERS
from app.utils.print_logger import registrar_impresion


def obtener_impresoras_disponibles() -> list[str]:
    """Obtiene lista de impresoras disponibles en Windows"""
    try:
        # En Windows, intentar usar wmic para listar impresoras
        resultado = subprocess.run(
            ["wmic", "printerconfig", "get", "name"],
            capture_output=True,
            text=True,
            timeout=5
        )
        
        if resultado.returncode == 0:
            lineas = resultado.stdout.strip().split("\n")
            impresoras = [l.strip() for l in lineas if l.strip() and l.strip() != "Name"]
            return impresoras
        
        # Fallback: retornar impresoras DNP conocidas
        return DNP_PRINTERS
    except Exception as e:
        print(f"⚠️ Advertencia: No se pudo obtener lista de impresoras: {e}")
        return DNP_PRINTERS


def imprimir_hoja(
    imagen: Image.Image,
    impresora: str,
    copias: int = 1,
    archivo_nombre: str = "foto.jpg"
) -> tuple[bool, str]:
    """
    Imprime una hoja en la impresora especificada.
    
    Args:
        imagen: Imagen PIL a imprimir
        impresora: Nombre de la impresora
        copias: Número de copias
        archivo_nombre: Nombre del archivo para el log
    
    Returns:
        (exitosa, mensaje_error_o_confirmacion)
    """
    try:
        # Guardar imagen temporalmente
        temp_path = Path("temp_print.jpg")
        imagen.save(temp_path, "JPEG", quality=95, dpi=(300, 300))
        
        # Usar comando de impresión nativa de Windows
        comando = [
            "powershell",
            "-Command",
            f"Start-Process '{temp_path}' -Verb Print -PrintTo '{impresora}' -WindowStyle Hidden"
        ]
        
        for _ in range(copias):
            resultado = subprocess.run(
                comando,
                capture_output=True,
                text=True,
                timeout=30
            )
            
            if resultado.returncode != 0:
                # Registrar error
                error_msg = resultado.stderr if resultado.stderr else "Error desconocido en impresión"
                registrar_impresion(archivo_nombre, "4x6", copias, exitosa=False, error=error_msg)
                
                # Limpiar archivo temporal
                if temp_path.exists():
                    temp_path.unlink()
                
                return False, error_msg
        
        # Registrar éxito
        registrar_impresion(archivo_nombre, "4x6", copias, exitosa=True)
        
        # Limpiar archivo temporal
        if temp_path.exists():
            temp_path.unlink()
        
        return True, f"✓ Impresión completada en {impresora}"
    
    except subprocess.TimeoutExpired:
        error_msg = "Timeout: La impresora no respondió"
        registrar_impresion(archivo_nombre, "4x6", copias, exitosa=False, error=error_msg)
        return False, error_msg
    
    except Exception as e:
        error_msg = f"Error de impresión: {str(e)}"
        registrar_impresion(archivo_nombre, "4x6", copias, exitosa=False, error=error_msg)
        return False, error_msg


def obtener_impresora_predeterminada() -> str:
    """Obtiene la impresora predeterminada del sistema"""
    try:
        resultado = subprocess.run(
            ["wmic", "printerconfig", "where", "default=true", "get", "name"],
            capture_output=True,
            text=True,
            timeout=5
        )
        
        if resultado.returncode == 0:
            lineas = resultado.stdout.strip().split("\n")
            for linea in lineas:
                linea = linea.strip()
                if linea and linea != "Name":
                    return linea
        
        # Fallback a la primera DNP disponible
        return DNP_PRINTERS[0] if DNP_PRINTERS else "Microsoft Print to PDF"
    except Exception:
        return "Microsoft Print to PDF"
