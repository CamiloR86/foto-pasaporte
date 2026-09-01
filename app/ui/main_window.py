"""Pantalla principal: lista de fotos procesadas y botón New"""

import customtkinter as ctk
from pathlib import Path
from PIL import Image, ImageTk
import threading
from tkinter import filedialog, messagebox
from app.ui.edit_window import EditWindow
from app.core.background_remover import remover_fondo
from app.utils.config_loader import cargar_config
from constants import SAVED_PHOTOS_DIR, ASSETS_DIR


class MainWindow:
    """Ventana principal de la aplicación"""
    
    def __init__(self):
        self.config = cargar_config()
        self.root = ctk.CTk()
        self.root.title("Foto Pasaporte - Lista de Fotos")
        self.root.geometry("800x600")
        
        # Crear carpetas necesarias
        SAVED_PHOTOS_DIR.mkdir(parents=True, exist_ok=True)
        
        self._crear_ui()
        self._cargar_lista_fotos()
    
    def _crear_ui(self) -> None:
        """Crea la interfaz de usuario"""
        # Frame principal
        main_frame = ctk.CTkFrame(self.root)
        main_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Título
        titulo = ctk.CTkLabel(
            main_frame,
            text="📋 Fotos Procesadas",
            font=("Arial", 20, "bold")
        )
        titulo.pack(pady=10)
        
        # Frame de lista (con scroll)
        lista_frame = ctk.CTkScrollableFrame(main_frame)
        lista_frame.pack(fill="both", expand=True, pady=10)
        
        self.lista_fotos_frame = lista_frame
        
        # Botones inferiores
        button_frame = ctk.CTkFrame(main_frame)
        button_frame.pack(fill="x", pady=10)
        
        self.nuevo_btn = ctk.CTkButton(
            button_frame,
            text="📷 New Photo",
            command=self._cargar_nueva_foto,
            fg_color="#4CAF50",
            hover_color="#45a049",
            font=("Arial", 14, "bold")
        )
        self.nuevo_btn.pack(side="left", padx=5)
        
        actualizar_btn = ctk.CTkButton(
            button_frame,
            text="🔄 Refresh",
            command=self._cargar_lista_fotos,
            font=("Arial", 12)
        )
        actualizar_btn.pack(side="left", padx=5)
        
        # Frame para barra de progreso (inicialmente oculto)
        self.progress_frame = ctk.CTkFrame(main_frame)
        self.progress_frame.pack(fill="x", pady=5)
        
        self.progress_label = ctk.CTkLabel(
            self.progress_frame,
            text="Procesando foto... (Primera vez: ~10 seg)",
            font=("Arial", 11)
        )
        self.progress_label.pack(pady=5)
        
        self.progress_bar = ctk.CTkProgressBar(
            self.progress_frame,
            mode="indeterminate"
        )
        self.progress_bar.pack(fill="x", padx=10, pady=5)
        
        # Ocultar progress frame inicialmente
        self.progress_frame.pack_forget()
    
    def _cargar_lista_fotos(self) -> None:
        """Carga la lista de fotos guardadas"""
        # Limpiar frame anterior
        for widget in self.lista_fotos_frame.winfo_children():
            widget.destroy()
        
        # Obtener archivos JPG
        archivos = sorted(SAVED_PHOTOS_DIR.glob("*.jpg"))
        
        if not archivos:
            vacio = ctk.CTkLabel(
                self.lista_fotos_frame,
                text="No hay fotos procesadas aún",
                text_color="gray",
                font=("Arial", 12)
            )
            vacio.pack(pady=20)
            return
        
        # Mostrar cada foto
        for archivo in archivos:
            self._crear_item_foto(archivo)
    
    def _crear_item_foto(self, ruta: Path) -> None:
        """Crea un item de foto en la lista"""
        item_frame = ctk.CTkFrame(
            self.lista_fotos_frame,
            fg_color="#2b2b2b",
            border_width=1,
            border_color="#444"
        )
        item_frame.pack(fill="x", pady=5, padx=5)
        
        # Nombre del archivo
        nombre = ctk.CTkLabel(
            item_frame,
            text=f"📷 {ruta.name}",
            font=("Arial", 12, "bold")
        )
        nombre.pack(side="left", padx=10, pady=8)
        
        # Botones
        editar_btn = ctk.CTkButton(
            item_frame,
            text="✏️ Edit",
            command=lambda: self._abrir_edicion(ruta),
            width=80,
            font=("Arial", 10)
        )
        editar_btn.pack(side="right", padx=5, pady=8)
        
        eliminar_btn = ctk.CTkButton(
            item_frame,
            text="🗑️ Delete",
            command=lambda: self._eliminar_foto(ruta),
            fg_color="#f44336",
            hover_color="#da190b",
            width=80,
            font=("Arial", 10)
        )
        eliminar_btn.pack(side="right", padx=5, pady=8)
    
    def _cargar_nueva_foto(self) -> None:
        """Abre diálogo para cargar una nueva foto"""
        archivo = filedialog.askopenfilename(
            title="Seleccionar foto JPG",
            filetypes=[("JPEG files", "*.jpg *.jpeg"), ("All files", "*.*")]
        )
        
        if not archivo:
            return
        
        # Deshabilitar botón y mostrar progreso
        self.nuevo_btn.configure(state="disabled")
        self.progress_frame.pack(fill="x", pady=5, after=self.lista_fotos_frame)
        self.progress_bar.start()
        
        # Procesar en thread separado
        thread = threading.Thread(
            target=self._procesar_foto_background,
            args=(Path(archivo),),
            daemon=True
        )
        thread.start()
    
    def _procesar_foto_background(self, archivo: Path) -> None:
        """Procesa la foto en background sin congelar UI"""
        try:
            # Procesar foto (operación lenta)
            imagen = remover_fondo(archivo)
            
            # Volver a thread principal para abrir ventana
            self.root.after(
                0,
                lambda: self._abrir_ventana_edicion(imagen)
            )
        
        except Exception as e:
            # Mostrar error en thread principal
            self.root.after(
                0,
                lambda: self._mostrar_error(f"Error procesando foto: {str(e)}")
            )
        
        finally:
            # Ocultar progreso y habilitar botón en thread principal
            self.root.after(0, self._ocultar_progreso)
    
    def _abrir_ventana_edicion(self, imagen: Image.Image) -> None:
        """Abre la ventana de edición con la imagen procesada"""
        try:
            EditWindow(self.root, imagen, self._cargar_lista_fotos)
        except Exception as e:
            self._mostrar_error(f"Error abriendo editor: {str(e)}")
    
    def _ocultar_progreso(self) -> None:
        """Oculta la barra de progreso y habilita botón"""
        self.progress_bar.stop()
        self.progress_frame.pack_forget()
        self.nuevo_btn.configure(state="normal")
    
    def _abrir_edicion(self, ruta: Path) -> None:
        """Abre una foto existente para editar"""
        try:
            imagen = Image.open(ruta)
            EditWindow(self.root, imagen, self._cargar_lista_fotos)
        except Exception as e:
            self._mostrar_error(f"Error abriendo foto: {str(e)}")
    
    def _eliminar_foto(self, ruta: Path) -> None:
        """Elimina una foto de la lista"""
        try:
            ruta.unlink()
            self._cargar_lista_fotos()
        except Exception as e:
            self._mostrar_error(f"Error eliminando foto: {str(e)}")
    
    def _mostrar_error(self, mensaje: str) -> None:
        """Muestra un diálogo de error"""
        messagebox.showerror("Error", mensaje)
    
    def run(self) -> None:
        """Inicia la aplicación"""
        self.root.mainloop()
