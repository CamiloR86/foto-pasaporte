"""Punto de entrada de la aplicación Foto Pasaporte"""

import sys
from pathlib import Path

# Asegurar que el módulo app esté disponible
sys.path.insert(0, str(Path(__file__).parent))

from app.ui.main_window import MainWindow


def main():
    """Inicia la aplicación"""
    try:
        app = MainWindow()
        app.run()
    except Exception as e:
        print(f"❌ Error al iniciar la aplicación: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
