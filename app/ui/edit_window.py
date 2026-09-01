"""Ventana de edición: ajustes, vista previa y impresión"""

import customtkinter as ctk
from PIL import Image, ImageTk
from tkinter import messagebox
import threading
from app.core.image_processor import ImageProcessor
from app.core.sheet_builder import construir_hoja
from app.core.printer import (
    imprimir_hoja,
    obtener_impresoras_disponibles,
    obtener_impresora_predeterminada
)
from app.utils.config_loader import cargar_config
from constants import SAVED_PHOTOS_DIR


class EditWindow:
    """Ventana de edición de foto"""
    
    def __init__(self, parent, imagen: Image.Image, callback=None):
        self.parent = parent
        self.callback = callback
        self.config = cargar_config()
        self.imagen_original = imagen.convert("RGB")
        self.processor = ImageProcessor(self.imagen_original)
        self.impresion_exitosa = False
        
        # Crear ventana
        self.ventana = ctk.CTkToplevel(parent)
        self.ventana.title("Edición - Foto Pasaporte")
        self.ventana.geometry("1000x700")
        
        # Prevenir cerrar sin guardar
        self.ventana.protocol("WM_DELETE_WINDOW", self._on_closing)
        
        self._crear_ui()
        self._actualizar_preview()
    
    def _crear_ui(self) -> None:
        """Crea la interfaz de edición"""
        # Frame principal con dos columnas
        main_frame = ctk.CTkFrame(self.ventana)
        main_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # COLUMNA IZQUIERDA: Preview
        left_frame = ctk.CTkFrame(main_frame)
        left_frame.pack(side="left", fill="both", expand=True, padx=5)
        
        titulo_left = ctk.CTkLabel(
            left_frame,
            text="Vista Previa",
            font=("Arial", 14, "bold")
        )
        titulo_left.pack(pady=5)
        
        # Canvas para mostrar imagen
        self.canvas = ctk.CTkCanvas(
            left_frame,
            width=400,
            height=600,
            bg="#1a1a1a"
        )
        self.canvas.pack(fill="both", expand=True, pady=5)
        self.imagen_photo = None
        
        # COLUMNA DERECHA: Controles
        right_frame = ctk.CTkFrame(main_frame)
        right_frame.pack(side="right", fill="both", padx=5)
        
        titulo_right = ctk.CTkLabel(
            right_frame,
            text="Controles",
            font=("Arial", 14, "bold")
        )
        titulo_right.pack(pady=5)
        
        # Frame scrolleable para controles
        scroll_frame = ctk.CTkScrollableFrame(right_frame)
        scroll_frame.pack(fill="both", expand=True, padx=5, pady=5)
        
        # --- ZOOM ---
        zoom_label = ctk.CTkLabel(
            scroll_frame,
            text="🔍 Zoom",
            font=("Arial", 12, "bold")
        )
        zoom_label.pack(pady=(10, 5))
        
        self.zoom_slider = ctk.CTkSlider(
            scroll_frame,
            from_=0.5,
            to=3.0,
            number_of_steps=25,
            command=self._on_zoom_change
        )
        self.zoom_slider.set(1.0)
        self.zoom_slider.pack(fill="x", padx=10)
        
        self.zoom_label_value = ctk.CTkLabel(
            scroll_frame,
            text="1.0x",
            font=("Arial", 10),
            text_color="gray"
        )
        self.zoom_label_value.pack()
        
        # --- BRILLO ---
        brillo_label = ctk.CTkLabel(
            scroll_frame,
            text="☀️ Brillo",
            font=("Arial", 12, "bold")
        )
        brillo_label.pack(pady=(15, 5))
        
        self.brillo_slider = ctk.CTkSlider(
            scroll_frame,
            from_=0.5,
            to=2.0,
            number_of_steps=30,
            command=self._on_brillo_change
        )
        self.brillo_slider.set(1.0)
        self.brillo_slider.pack(fill="x", padx=10)
        
        self.brillo_label_value = ctk.CTkLabel(
            scroll_frame,
            text="1.0",
            font=("Arial", 10),
            text_color="gray"
        )
        self.brillo_label_value.pack()
        
        # --- CONTRASTE ---
        contraste_label = ctk.CTkLabel(
            scroll_frame,
            text="◐ Contraste",
            font=("Arial", 12, "bold")
        )
        contraste_label.pack(pady=(15, 5))
        
        self.contraste_slider = ctk.CTkSlider(
            scroll_frame,
            from_=0.5,
            to=2.0,
            number_of_steps=30,
            command=self._on_contraste_change
        )
        self.contraste_slider.set(1.0)
        self.contraste_slider.pack(fill="x", padx=10)
        
        self.contraste_label_value = ctk.CTkLabel(
            scroll_frame,
            text="1.0",
            font=("Arial", 10),
            text_color="gray"
        )
        self.contraste_label_value.pack()
        
        # --- MOVIMIENTO ---
        move_label = ctk.CTkLabel(
            scroll_frame,
            text="↑↓←→ Mover",
            font=("Arial", 12, "bold")
        )
        move_label.pack(pady=(15, 5))
        
        # Frame para botones de movimiento
        move_frame = ctk.CTkFrame(scroll_frame)
        move_frame.pack(padx=10, pady=5)
        
        # Arriba
        up_btn = ctk.CTkButton(
            move_frame,
            text="↑",
            width=40,
            command=lambda: self._mover(0, -1)
        )
        up_btn.grid(row=0, column=1, padx=5, pady=5)
        
        # Izquierda
        left_btn = ctk.CTkButton(
            move_frame,
            text="←",
            width=40,
            command=lambda: self._mover(-1, 0)
        )
        left_btn.grid(row=1, column=0, padx=5, pady=5)
        
        # Reset
        reset_btn = ctk.CTkButton(
            move_frame,
            text="↺",
            width=40,
            command=self._reset
        )
        reset_btn.grid(row=1, column=1, padx=5, pady=5)
        
        # Derecha
        right_btn = ctk.CTkButton(
            move_frame,
            text="→",
            width=40,
            command=lambda: self._mover(1, 0)
        )
        right_btn.grid(row=1, column=2, padx=5, pady=5)
        
        # Abajo
        down_btn = ctk.CTkButton(
            move_frame,
            text="↓",
            width=40,
            command=lambda: self._mover(0, 1)
        )
        down_btn.grid(row=2, column=1, padx=5, pady=5)
        
        # --- IMPRESORA ---
        impresora_label = ctk.CTkLabel(
            scroll_frame,
            text="🖨️ Impresora",
            font=("Arial", 12, "bold")
        )
        impresora_label.pack(pady=(15, 5))
        
        impresoras = obtener_impresoras_disponibles()
        self.impresora_var = ctk.StringVar(
            value=obtener_impresora_predeterminada()
        )
        
        self.impresora_dropdown = ctk.CTkComboBox(
            scroll_frame,
            values=impresoras,
            variable=self.impresora_var,
            state="readonly"
        )
        self.impresora_dropdown.pack(fill="x", padx=10, pady=5)
        
        # --- BOTONES DE ACCIÓN ---
        botones_frame = ctk.CTkFrame(scroll_frame)
        botones_frame.pack(fill="x", padx=10, pady=(20, 10))
        
        self.print_btn = ctk.CTkButton(
            botones_frame,
            text="🖨️ PRINT",
            command=self._imprimir,
            fg_color="#2196F3",
            hover_color="#0b7dda",
            font=("Arial", 12, "bold"),
            height=40
        )
        self.print_btn.pack(fill="x", pady=5)
        
        self.save_btn = ctk.CTkButton(
            botones_frame,
            text="💾 SAVE JPG",
            command=self._guardar,
            fg_color="#4CAF50",
            hover_color="#45a049",
            font=("Arial", 12, "bold"),
            height=40,
            state="disabled"
        )
        self.save_btn.pack(fill="x", pady=5)
        
        cancel_btn = ctk.CTkButton(
            botones_frame,
            text="❌ Cancelar",
            command=self._on_closing,
            fg_color="#f44336",
            hover_color="#da190b",
            font=("Arial", 12)
        )
        cancel_btn.pack(fill="x", pady=5)
        
        # Barra de progreso para impresión (inicialmente oculta)
        self.progress_frame = ctk.CTkFrame(botones_frame)
        self.progress_frame.pack(fill="x", pady=5)
        
        self.progress_label_print = ctk.CTkLabel(
            self.progress_frame,
            text="Imprimiendo...",
            font=("Arial", 10)
        )
        self.progress_label_print.pack(pady=3)
        
        self.progress_bar_print = ctk.CTkProgressBar(
            self.progress_frame,
            mode="indeterminate"
        )
        self.progress_bar_print.pack(fill="x", pady=3)
        
        self.progress_frame.pack_forget()
    
    def _actualizar_preview(self) -> None:
        """Actualiza la vista previa de la imagen"""
        # Obtener imagen procesada
        imagen_editada = self.processor.get_imagen()
        
        # Construir hoja
        hoja = construir_hoja(imagen_editada, self.config["formato_hoja"])
        
        # Mostrar en canvas
        # Redimensionar para que quepa en el canvas
        max_width, max_height = 400, 600
        ratio = min(max_width / hoja.width, max_height / hoja.height)
        nueva_size = (int(hoja.width * ratio), int(hoja.height * ratio))
        hoja_redim = hoja.resize(nueva_size, Image.LANCZOS)
        
        self.imagen_photo = ImageTk.PhotoImage(hoja_redim)
        self.canvas.delete("all")
        self.canvas.create_image(200, 300, image=self.imagen_photo)
    
    def _on_zoom_change(self, valor) -> None:
        """Callback cuando cambia el zoom"""
        self.processor.zoom(float(valor))
        self.zoom_label_value.configure(text=f"{float(valor):.1f}x")
        self._actualizar_preview()
    
    def _on_brillo_change(self, valor) -> None:
        """Callback cuando cambia el brillo"""
        self.processor.ajustar_brillo(float(valor))
        self.brillo_label_value.configure(text=f"{float(valor):.1f}")
        self._actualizar_preview()
    
    def _on_contraste_change(self, valor) -> None:
        """Callback cuando cambia el contraste"""
        self.processor.ajustar_contraste(float(valor))
        self.contraste_label_value.configure(text=f"{float(valor):.1f}")
        self._actualizar_preview()
    
    def _mover(self, dx: int, dy: int) -> None:
        """Mueve la imagen"""
        self.processor.mover(dx, dy)
        self._actualizar_preview()
    
    def _reset(self) -> None:
        """Reinicia todos los ajustes"""
        self.processor.reset()
        self.zoom_slider.set(1.0)
        self.brillo_slider.set(1.0)
        self.contraste_slider.set(1.0)
        self.zoom_label_value.configure(text="1.0x")
        self.brillo_label_value.configure(text="1.0")
        self.contraste_label_value.configure(text="1.0")
        self._actualizar_preview()
    
    def _imprimir(self) -> None:
        """Imprime la hoja (en thread separado)"""
        # Deshabilitar botones
        self.print_btn.configure(state="disabled")
        self.save_btn.configure(state="disabled")
        
        # Mostrar progreso
        self.progress_frame.pack(fill="x", pady=5)
        self.progress_bar_print.start()
        
        # Procesar en thread separado
        thread = threading.Thread(
            target=self._imprimir_background,
            daemon=True
        )
        thread.start()
    
    def _imprimir_background(self) -> None:
        """Imprime en background sin congelar UI"""
        try:
            # Obtener imagen editada
            imagen_editada = self.processor.get_imagen()
            hoja = construir_hoja(imagen_editada, self.config["formato_hoja"])
            
            # Imprimir
            impresora = self.impresora_var.get()
            exitosa, mensaje = imprimir_hoja(hoja, impresora, archivo_nombre="foto_editada.jpg")
            
            # Mostrar resultado en thread principal
            if exitosa:
                self.ventana.after(
                    0,
                    lambda: self._impresion_exitosa(mensaje)
                )
            else:
                self.ventana.after(
                    0,
                    lambda: self._impresion_fallida(mensaje)
                )
        
        except Exception as e:
            self.ventana.after(
                0,
                lambda: self._impresion_fallida(f"Error: {str(e)}")
            )
        
        finally:
            # Ocultar progreso en thread principal
            self.ventana.after(0, self._ocultar_progreso_print)
    
    def _impresion_exitosa(self, mensaje: str) -> None:
        """Maneja impresión exitosa"""
        messagebox.showinfo("Éxito", mensaje)
        self.impresion_exitosa = True
        self.save_btn.configure(state="normal")
    
    def _impresion_fallida(self, mensaje: str) -> None:
        """Maneja fallo de impresión"""
        messagebox.showerror("Error de Impresión", mensaje)
    
    def _ocultar_progreso_print(self) -> None:
        """Oculta barra de progreso de impresión"""
        self.progress_bar_print.stop()
        self.progress_frame.pack_forget()
        self.print_btn.configure(state="normal")
        if not self.impresion_exitosa:
            self.save_btn.configure(state="disabled")
    
    def _guardar(self) -> None:
        """Guarda la foto editada"""
        if not self.impresion_exitosa:
            messagebox.showwarning("Advertencia", "Primero debe imprimir la foto")
            return
        
        try:
            # Guardar imagen
            imagen_editada = self.processor.get_imagen()
            
            # Obtener nombre del archivo
            import datetime
            timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
            nombre_archivo = f"foto_{timestamp}.jpg"
            ruta_guardado = SAVED_PHOTOS_DIR / nombre_archivo
            
            imagen_editada.save(ruta_guardado, "JPEG", quality=95, dpi=(300, 300))
            
            messagebox.showinfo("Éxito", f"Foto guardada: {nombre_archivo}")
            
            # Cerrar ventana y actualizar lista
            if self.callback:
                self.callback()
            self.ventana.destroy()
        
        except Exception as e:
            messagebox.showerror("Error", f"Error al guardar: {str(e)}")
    
    def _on_closing(self) -> None:
        """Maneja el cierre de la ventana"""
        self.ventana.destroy()
