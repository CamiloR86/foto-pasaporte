# Foto Pasaporte

Aplicación de escritorio para Windows 10 que permite tomar fotos de pasaporte estilo US (2x2") con remoción automática de fondo y envío directo a impresoras DNP.

## Requisitos

- Windows 10
- Python 3.14
- Impresora DNP RX1 HS o DS40 instalada con sus drivers

## Instalación

```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

## Uso

```bash
python main.py
```

## Configuración (solo técnico)

Editar `config.ini` en la raíz antes de instalar en cada máquina:

```ini
[hoja]
formato_hoja = 4x6   # 4x6" → 2 fotos por hoja
# formato_hoja = 6x8 # 6x8" → 4 fotos por hoja
```

El valor depende del ribbon instalado en la impresora DNP:
- Ribbon 4x6 → `formato_hoja = 4x6`
- Ribbon 6x8 → `formato_hoja = 6x8`

**El operador nunca necesita tocar este archivo.**

## Flujo del operador

1. Abrir la app → ver lista de fotos procesadas
2. Botón **New** → cargar foto JPG desde cámara
3. La app remueve el fondo y lo pone blanco puro
4. Ajustar posición con flechas, zoom, brillo y contraste
5. Botón **Print** → imprime la hoja completa en la DNP
6. Tras confirmación de impresión exitosa → **Save Jpg** se desbloquea
7. Desde la lista principal se pueden reimprimir fotos guardadas

## Estructura del proyecto

```
foto-pasaporte/
├── main.py                  # Punto de entrada
├── constants.py             # Constantes globales (tamaños, DPI, rutas)
├── config.ini               # Configuración de hoja (editar al instalar)
├── requirements.txt
├── app/
│   ├── ui/
│   │   ├── main_window.py   # Lista de fotos + botón New
│   │   └── edit_window.py   # Edición, Print, Save Jpg
│   ├── core/
│   │   ├── background_remover.py  # rembg → fondo blanco
│   │   ├── image_processor.py     # mover, zoom, brillo, contraste
│   │   ├── sheet_builder.py       # arma hoja 4x6 o 6x8
│   │   └── printer.py             # envío a DNP + confirmación
│   └── utils/
│       ├── config_loader.py       # lee config.ini
│       └── print_logger.py        # log de impresiones exitosas
├── assets/                  # Recursos gráficos (guías US, iconos)
├── logs/                    # impresiones.log (generado automáticamente)
└── saved_photos/            # JPGs exportados tras impresión exitosa
```

## Log de impresiones

Cada impresión exitosa se registra en `logs/impresiones.log`:

```
2026-05-04 14:23:11 | OK    | 4x6 | copias=1 | cliente_001.jpg
2026-05-04 14:31:45 | FALLO | Error de comunicación con impresora | cliente_002.jpg
```
