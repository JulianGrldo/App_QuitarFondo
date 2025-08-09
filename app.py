import os
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from PIL import Image, ImageTk
import threading
import numpy as np
import time

# Importar módulos propios
from image_processor import ImageProcessor
from config import Config, ConfigDialog
from batch_processor import BatchProcessor

class QuitarFondoApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Quitar Fondo - Removedor de fondos de imágenes")
        self.root.geometry("1000x700")
        self.root.configure(bg="#f0f0f0")
        self.root.resizable(True, True)
        
        # Cargar configuración
        self.config = Config()
        
        # Variables
        self.input_path = ""
        self.output_path = ""
        self.original_image = None
        self.processed_image = None
        self.processing = False
        
        # Aplicar tema
        self.apply_theme()
        
        # Crear interfaz
        self.create_widgets()
        
    def apply_theme(self):
        """Aplica el tema seleccionado en la configuración"""
        theme = self.config.get("theme", "modern")
        
        if theme == "dark":
            bg_color = "#333333"
            fg_color = "#ffffff"
            button_bg = "#555555"
            canvas_bg = "#444444"
            accent_color = "#1d3a6d"
        elif theme == "modern":
            # Paleta moderna basada en los colores proporcionados
            bg_color = "#d6e4f5"  # Link Water
            fg_color = "#1d3a6d"  # Biscay (oscuro para texto)
            button_bg = "#7bb7d1"  # Half Baked
            canvas_bg = "#a4c9df"  # Regent St Blue
            accent_color = "#4aa0c4"  # Pelorous
        else:  # light
            bg_color = "#f0f0f0"
            fg_color = "#333333"
            button_bg = None  # Usar el predeterminado
            canvas_bg = "#e0e0e0"
            accent_color = "#2196F3"
        
        self.root.configure(bg=bg_color)
        
        # Guardar colores para usar en widgets
        self.theme = {
            "bg": bg_color,
            "fg": fg_color,
            "button_bg": button_bg,
            "canvas_bg": canvas_bg,
            "accent_color": accent_color
        }
    
    def create_widgets(self):
        # Frame principal
        main_frame = tk.Frame(self.root, bg=self.theme["bg"])
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Título con estilo moderno
        title_frame = tk.Frame(main_frame, bg=self.theme["bg"])
        title_frame.pack(fill=tk.X, pady=(0, 20))
        
        # Icono de la aplicación junto al título
        try:
            icon_image = Image.open("appIcon.ico")
            icon_image = icon_image.resize((40, 40), Image.LANCZOS)
            icon_photo = ImageTk.PhotoImage(icon_image)
            icon_label = tk.Label(title_frame, image=icon_photo, bg=self.theme["bg"])
            icon_label.image = icon_photo  # Mantener referencia
            icon_label.pack(side=tk.LEFT, padx=(0, 10))
        except Exception as e:
            print(f"No se pudo cargar el icono: {e}")
        
        title_label = tk.Label(
            title_frame, 
            text="Quitar Fondo", 
            font=("Segoe UI", 28, "bold"),
            bg=self.theme["bg"],
            fg=self.theme["accent_color"]
        )
        title_label.pack(side=tk.LEFT)
        
        # Frame para botones superiores
        button_frame = tk.Frame(main_frame, bg=self.theme["bg"])
        button_frame.pack(fill=tk.X, pady=(0, 10))
        
        # Estilo moderno para botones
        button_style = {
            "font": ("Segoe UI", 11),
            "fg": "white",
            "padx": 15,
            "pady": 8,
            "relief": tk.FLAT,
            "cursor": "hand2",
            "borderwidth": 0
        }
        
        # Botón para abrir imagen
        self.open_button = tk.Button(
            button_frame,
            text="Abrir Imagen",
            command=self.open_image,
            bg="#7bb7d1",  # Half Baked
            **button_style
        )
        self.open_button.pack(side=tk.LEFT, padx=(0, 10))
        
        # Botón para procesar imagen
        self.process_button = tk.Button(
            button_frame,
            text="Procesar Imagen",
            command=self.process_image_thread,
            bg="#4aa0c4",  # Pelorous
            **button_style,
            state=tk.DISABLED
        )
        self.process_button.pack(side=tk.LEFT, padx=(0, 10))
        
        # Botón de configuración
        self.config_button = tk.Button(
            button_frame,
            text="Configuración",
            command=self.open_config_dialog,
            bg="#1d3a6d",  # Biscay
            **button_style
        )
        self.config_button.pack(side=tk.RIGHT)
        
        # Botón para guardar imagen
        self.save_button = tk.Button(
            button_frame,
            text="Guardar Imagen",
            command=self.save_image,
            bg="#4aa0c4",  # Pelorous
            **button_style,
            state=tk.DISABLED
        )
        self.save_button.pack(side=tk.LEFT, padx=(0, 10))
        
        # Botón para procesamiento por lotes
        self.batch_button = tk.Button(
            button_frame,
            text="Procesamiento por Lotes",
            command=self.open_batch_processor,
            bg="#1d3a6d",  # Biscay
            **button_style
        )
        self.batch_button.pack(side=tk.LEFT)
        
        # Frame para las imágenes con estilo moderno
        image_frame = tk.Frame(main_frame, bg=self.theme["bg"])
        image_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        
        # Estilo moderno para los marcos de imágenes
        frame_style = {
            "font": ("Segoe UI", 12),
            "bg": self.theme["bg"],
            "fg": self.theme["accent_color"],
            "highlightbackground": self.theme["accent_color"],
            "highlightthickness": 1,
            "bd": 0
        }
        
        # Frame para imagen original
        original_frame = tk.LabelFrame(image_frame, text="Imagen Original", **frame_style)
        original_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))
        
        # Canvas para imagen original con bordes redondeados
        self.original_canvas = tk.Canvas(
            original_frame, 
            bg=self.theme["canvas_bg"], 
            relief=tk.FLAT, 
            bd=0,
            highlightbackground=self.theme["canvas_bg"],
            highlightthickness=0
        )
        self.original_canvas.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Frame para imagen procesada
        processed_frame = tk.LabelFrame(image_frame, text="Imagen Sin Fondo", **frame_style)
        processed_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        # Canvas para imagen procesada con bordes redondeados
        self.processed_canvas = tk.Canvas(
            processed_frame, 
            bg=self.theme["canvas_bg"], 
            relief=tk.FLAT, 
            bd=0,
            highlightbackground=self.theme["canvas_bg"],
            highlightthickness=0
        )
        self.processed_canvas.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Barra de progreso con estilo moderno
        self.progress_frame = tk.Frame(main_frame, bg=self.theme["bg"])
        self.progress_frame.pack(fill=tk.X, pady=(10, 0))
        
        # Estilo para la barra de progreso
        style = ttk.Style()
        style.theme_use('default')
        style.configure(
            "Custom.Horizontal.TProgressbar",
            troughcolor=self.theme["canvas_bg"],
            background=self.theme["accent_color"],
            thickness=6
        )
        
        self.progress_label = tk.Label(
            self.progress_frame, 
            text="Estado: Esperando imagen...", 
            font=("Segoe UI", 10),
            bg=self.theme["bg"],
            fg=self.theme["accent_color"],
            anchor="w"
        )
        self.progress_label.pack(fill=tk.X)
        
        self.progress_bar = ttk.Progressbar(
            self.progress_frame, 
            orient=tk.HORIZONTAL, 
            length=100, 
            mode='indeterminate',
            style="Custom.Horizontal.TProgressbar"
        )
        self.progress_bar.pack(fill=tk.X, pady=(5, 0))
        
        # Información de la aplicación con estilo moderno
        info_frame = tk.Frame(main_frame, bg=self.theme["bg"])
        info_frame.pack(fill=tk.X, pady=(10, 0))
        
        info_text = "Desarrollado con ❤️ por Julian Grldo | Quitar Fondo v1.1"
        info_label = tk.Label(
            info_frame, 
            text=info_text, 
            font=("Segoe UI", 9),
            bg=self.theme["bg"],
            fg=self.theme["accent_color"]
        )
        info_label.pack()
    
    def open_image(self):
        # Abrir diálogo para seleccionar imagen
        initial_dir = self.config.get("last_input_dir", os.path.expanduser("~"))
        file_path = filedialog.askopenfilename(
            title="Seleccionar Imagen",
            initialdir=initial_dir,
            filetypes=[("Imágenes", "*.png *.jpg *.jpeg *.bmp"), ("Todos los archivos", "*.*")]
        )
        
        if file_path:
            try:
                self.input_path = file_path
                self.original_image = Image.open(file_path)
                
                # Actualizar último directorio de entrada
                self.config.update_last_dirs(input_dir=os.path.dirname(file_path))
                
                # Redimensionar imagen si es necesario
                max_size = self.config.get("max_size", 1500)
                self.original_image = ImageProcessor.resize_image(self.original_image, (max_size, max_size))
                
                # Mostrar imagen original
                self.display_image(self.original_image, self.original_canvas)
                
                # Habilitar botón de procesamiento
                self.process_button.config(state=tk.NORMAL)
                self.save_button.config(state=tk.DISABLED)
                self.progress_label.config(text=f"Estado: Imagen cargada - {os.path.basename(file_path)}")
                
                # Limpiar imagen procesada si existe
                self.processed_canvas.delete("all")
                self.processed_image = None
                
            except Exception as e:
                messagebox.showerror("Error", f"No se pudo abrir la imagen: {str(e)}")
    
    def process_image_thread(self):
        if self.processing:
            return
        
        if not self.original_image:
            messagebox.showinfo("Información", "Por favor, primero abra una imagen.")
            return
        
        # Iniciar procesamiento en un hilo separado
        self.processing = True
        self.progress_bar.start(10)
        self.progress_label.config(text="Estado: Procesando imagen...")
        self.process_button.config(state=tk.DISABLED)
        self.open_button.config(state=tk.DISABLED)
        
        thread = threading.Thread(target=self.process_image)
        thread.daemon = True
        thread.start()
    
    def process_image(self):
        try:
            # Obtener configuración
            model = self.config.get("model", "u2net")
            alpha_matting = self.config.get("alpha_matting", True)
            alpha_matting_foreground_threshold = self.config.get("alpha_matting_foreground_threshold", 240)
            alpha_matting_background_threshold = self.config.get("alpha_matting_background_threshold", 10)
            alpha_matting_erode_size = self.config.get("alpha_matting_erode_size", 10)
            post_process_mask = self.config.get("post_process_mask", False)
            
            # Procesar imagen para quitar fondo
            self.processed_image, processing_time = ImageProcessor.remove_background(self.original_image)
            
            # Mejorar transparencia si está habilitado
            if post_process_mask:
                self.processed_image = ImageProcessor.enhance_transparency(self.processed_image)
            
            # Actualizar interfaz en el hilo principal
            self.root.after(0, self.update_after_processing, processing_time)
            
        except Exception as e:
            self.root.after(0, lambda: self.show_error(f"Error al procesar la imagen: {str(e)}"))
    
    def update_after_processing(self, processing_time):
        # Mostrar imagen procesada
        self.display_image(self.processed_image, self.processed_canvas)
        
        # Actualizar estado
        self.progress_bar.stop()
        self.progress_label.config(text=f"Estado: Procesamiento completado en {processing_time:.2f} segundos")
        
        # Habilitar botones
        self.save_button.config(state=tk.NORMAL)
        self.open_button.config(state=tk.NORMAL)
        self.process_button.config(state=tk.NORMAL)
        self.processing = False
    
    def show_error(self, message):
        messagebox.showerror("Error", message)
        self.progress_bar.stop()
        self.progress_label.config(text="Estado: Error en el procesamiento")
        self.open_button.config(state=tk.NORMAL)
        self.process_button.config(state=tk.NORMAL)
        self.processing = False
    
    def save_image(self):
        if not self.processed_image:
            messagebox.showinfo("Información", "No hay imagen procesada para guardar.")
            return
        
        # Abrir diálogo para guardar imagen
        initial_dir = self.config.get("last_output_dir", os.path.dirname(self.input_path) if self.input_path else os.path.expanduser("~"))
        initial_file = os.path.splitext(os.path.basename(self.input_path))[0] + "_sin_fondo.png" if self.input_path else "imagen_sin_fondo.png"
        
        file_path = filedialog.asksaveasfilename(
            title="Guardar Imagen",
            initialdir=initial_dir,
            initialfile=initial_file,
            defaultextension=".png",
            filetypes=[("PNG", "*.png"), ("Todos los archivos", "*.*")]
        )
        
        if file_path:
            try:
                # Guardar imagen procesada
                self.processed_image.save(file_path)
                self.output_path = file_path
                
                # Actualizar último directorio de salida
                self.config.update_last_dirs(output_dir=os.path.dirname(file_path))
                
                messagebox.showinfo("Éxito", f"Imagen guardada correctamente en:\n{file_path}")
                self.progress_label.config(text=f"Estado: Imagen guardada en {os.path.basename(file_path)}")
            except Exception as e:
                messagebox.showerror("Error", f"No se pudo guardar la imagen: {str(e)}")
    
    def display_image(self, img, canvas):
        if not img:
            return
        
        # Limpiar canvas
        canvas.delete("all")
        
        # Obtener dimensiones del canvas
        canvas_width = canvas.winfo_width()
        canvas_height = canvas.winfo_height()
        
        # Si el canvas aún no tiene dimensiones, usar valores predeterminados
        if canvas_width <= 1:
            canvas_width = 400
        if canvas_height <= 1:
            canvas_height = 400
        
        # Redimensionar imagen para ajustar al canvas manteniendo proporción
        img_width, img_height = img.size
        ratio = min(canvas_width/img_width, canvas_height/img_height)
        new_width = int(img_width * ratio)
        new_height = int(img_height * ratio)
        
        # Redimensionar imagen
        resized_img = img.resize((new_width, new_height), Image.LANCZOS)
        
        # Convertir a formato compatible con tkinter
        tk_img = ImageTk.PhotoImage(resized_img)
        
        # Guardar referencia para evitar que sea eliminada por el recolector de basura
        canvas.image = tk_img
        
        # Mostrar imagen en el centro del canvas
        x = (canvas_width - new_width) // 2
        y = (canvas_height - new_height) // 2
        canvas.create_image(x, y, anchor=tk.NW, image=tk_img)

    def open_config_dialog(self):
        """Abre el diálogo de configuración"""
        dialog = ConfigDialog(self.root, self.config)
        if dialog.result:
            # Si se guardó la configuración, aplicar cambios
            self.apply_theme()
            # Recrear widgets con el nuevo tema
            for widget in self.root.winfo_children():
                widget.destroy()
            self.create_widgets()
    
    def open_batch_processor(self):
        """Abre el procesador por lotes"""
        BatchProcessor(self.root)

def main():
    root = tk.Tk()
    app = QuitarFondoApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()