import os
import json
import tkinter as tk
from tkinter import ttk, messagebox

class Config:
    """
    Clase para manejar la configuración de la aplicación.
    """
    DEFAULT_CONFIG = {
        "model": "u2net",  # Modelo por defecto
        "alpha_matting": False,  # Usar alpha matting
        "alpha_matting_foreground_threshold": 240,  # Umbral para alpha matting
        "alpha_matting_background_threshold": 10,  # Umbral para alpha matting
        "alpha_matting_erode_size": 10,  # Tamaño de erosión para alpha matting
        "post_process_mask": False,  # Post-procesamiento de máscara
        "max_size": 1500,  # Tamaño máximo para redimensionar
        "last_input_dir": "",  # Último directorio de entrada
        "last_output_dir": "",  # Último directorio de salida
        "theme": "modern"  # Tema de la aplicación (modern/light/dark)
    }
    
    def __init__(self):
        self.config_dir = os.path.expanduser("~/.quitar_fondo")
        self.config_file = os.path.join(self.config_dir, "config.json")
        self.settings = self.load_config()
    
    def load_config(self):
        """
        Carga la configuración desde el archivo.
        Si no existe, crea una configuración por defecto.
        """
        if not os.path.exists(self.config_dir):
            os.makedirs(self.config_dir)
        
        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, 'r') as f:
                    config = json.load(f)
                # Asegurarse de que todos los valores por defecto estén presentes
                for key, value in self.DEFAULT_CONFIG.items():
                    if key not in config:
                        config[key] = value
                return config
            except Exception as e:
                print(f"Error al cargar configuración: {e}")
                return self.DEFAULT_CONFIG.copy()
        else:
            return self.DEFAULT_CONFIG.copy()
    
    def save_config(self):
        """
        Guarda la configuración actual en el archivo.
        """
        try:
            with open(self.config_file, 'w') as f:
                json.dump(self.settings, f, indent=4)
            return True
        except Exception as e:
            print(f"Error al guardar configuración: {e}")
            return False
    
    def get(self, key, default=None):
        """
        Obtiene un valor de configuración.
        """
        return self.settings.get(key, default)
    
    def set(self, key, value):
        """
        Establece un valor de configuración y lo guarda.
        """
        self.settings[key] = value
        return self.save_config()
    
    def update_last_dirs(self, input_dir=None, output_dir=None):
        """
        Actualiza los últimos directorios utilizados.
        """
        if input_dir:
            self.settings["last_input_dir"] = input_dir
        if output_dir:
            self.settings["last_output_dir"] = output_dir
        return self.save_config()

class ConfigDialog:
    """
    Diálogo para editar la configuración de la aplicación.
    """
    def __init__(self, parent, config):
        self.parent = parent
        self.config = config
        self.result = None
        
        # Crear ventana de diálogo
        self.dialog = tk.Toplevel(parent)
        self.dialog.title("Configuración")
        self.dialog.geometry("500x450")
        self.dialog.resizable(False, False)
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        # Centrar en la pantalla
        self.center_window()
        
        # Crear widgets
        self.create_widgets()
        
        # Hacer modal
        self.dialog.protocol("WM_DELETE_WINDOW", self.on_cancel)
        self.dialog.wait_window(self.dialog)
    
    def center_window(self):
        """
        Centra la ventana en la pantalla.
        """
        self.dialog.update_idletasks()
        width = self.dialog.winfo_width()
        height = self.dialog.winfo_height()
        x = (self.dialog.winfo_screenwidth() // 2) - (width // 2)
        y = (self.dialog.winfo_screenheight() // 2) - (height // 2)
        self.dialog.geometry('{}x{}+{}+{}'.format(width, height, x, y))
    
    def create_widgets(self):
        """
        Crea los widgets del diálogo.
        """
        # Frame principal
        main_frame = ttk.Frame(self.dialog, padding="20 20 20 20")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Notebook para pestañas
        notebook = ttk.Notebook(main_frame)
        notebook.pack(fill=tk.BOTH, expand=True, pady=(0, 20))
        
        # Pestaña de procesamiento
        processing_frame = ttk.Frame(notebook, padding="10 10 10 10")
        notebook.add(processing_frame, text="Procesamiento")
        
        # Modelo
        ttk.Label(processing_frame, text="Modelo:").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.model_var = tk.StringVar(value=self.config.get("model"))
        model_combo = ttk.Combobox(processing_frame, textvariable=self.model_var, state="readonly")
        model_combo["values"] = ("u2net", "u2netp", "u2net_human_seg")
        model_combo.grid(row=0, column=1, sticky=tk.W+tk.E, pady=5, padx=(10, 0))
        
        # Alpha matting
        self.alpha_matting_var = tk.BooleanVar(value=self.config.get("alpha_matting"))
        ttk.Checkbutton(processing_frame, text="Usar Alpha Matting", variable=self.alpha_matting_var).grid(
            row=1, column=0, columnspan=2, sticky=tk.W, pady=5)
        
        # Umbral de primer plano
        ttk.Label(processing_frame, text="Umbral de primer plano:").grid(row=2, column=0, sticky=tk.W, pady=5)
        self.fg_threshold_var = tk.IntVar(value=self.config.get("alpha_matting_foreground_threshold"))
        fg_scale = ttk.Scale(processing_frame, from_=0, to=255, variable=self.fg_threshold_var, orient=tk.HORIZONTAL)
        fg_scale.grid(row=2, column=1, sticky=tk.W+tk.E, pady=5, padx=(10, 0))
        ttk.Label(processing_frame, textvariable=self.fg_threshold_var).grid(row=2, column=2, padx=(5, 0))
        
        # Umbral de fondo
        ttk.Label(processing_frame, text="Umbral de fondo:").grid(row=3, column=0, sticky=tk.W, pady=5)
        self.bg_threshold_var = tk.IntVar(value=self.config.get("alpha_matting_background_threshold"))
        bg_scale = ttk.Scale(processing_frame, from_=0, to=255, variable=self.bg_threshold_var, orient=tk.HORIZONTAL)
        bg_scale.grid(row=3, column=1, sticky=tk.W+tk.E, pady=5, padx=(10, 0))
        ttk.Label(processing_frame, textvariable=self.bg_threshold_var).grid(row=3, column=2, padx=(5, 0))
        
        # Tamaño de erosión
        ttk.Label(processing_frame, text="Tamaño de erosión:").grid(row=4, column=0, sticky=tk.W, pady=5)
        self.erode_size_var = tk.IntVar(value=self.config.get("alpha_matting_erode_size"))
        erode_scale = ttk.Scale(processing_frame, from_=0, to=40, variable=self.erode_size_var, orient=tk.HORIZONTAL)
        erode_scale.grid(row=4, column=1, sticky=tk.W+tk.E, pady=5, padx=(10, 0))
        ttk.Label(processing_frame, textvariable=self.erode_size_var).grid(row=4, column=2, padx=(5, 0))
        
        # Post-procesamiento de máscara
        self.post_process_var = tk.BooleanVar(value=self.config.get("post_process_mask"))
        ttk.Checkbutton(processing_frame, text="Post-procesamiento de máscara", variable=self.post_process_var).grid(
            row=5, column=0, columnspan=2, sticky=tk.W, pady=5)
        
        # Tamaño máximo
        ttk.Label(processing_frame, text="Tamaño máximo (px):").grid(row=6, column=0, sticky=tk.W, pady=5)
        self.max_size_var = tk.IntVar(value=self.config.get("max_size"))
        max_size_entry = ttk.Entry(processing_frame, textvariable=self.max_size_var, width=10)
        max_size_entry.grid(row=6, column=1, sticky=tk.W, pady=5, padx=(10, 0))
        
        # Pestaña de apariencia
        appearance_frame = ttk.Frame(notebook, padding="10 10 10 10")
        notebook.add(appearance_frame, text="Apariencia")
        
        # Tema
        ttk.Label(appearance_frame, text="Tema:").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.theme_var = tk.StringVar(value=self.config.get("theme"))
        theme_combo = ttk.Combobox(appearance_frame, textvariable=self.theme_var, state="readonly")
        theme_combo["values"] = ("modern", "light", "dark")
        theme_combo.grid(row=0, column=1, sticky=tk.W, pady=5, padx=(10, 0))
        
        # Descripción del tema
        self.theme_desc = tk.StringVar()
        theme_desc_label = ttk.Label(appearance_frame, textvariable=self.theme_desc, wraplength=300)
        theme_desc_label.grid(row=1, column=0, columnspan=2, sticky=tk.W, pady=(5, 0))
        
        # Actualizar descripción cuando cambia el tema
        def update_theme_desc(*args):
            theme = self.theme_var.get()
            if theme == "modern":
                self.theme_desc.set("Tema moderno con colores suaves y bordes redondeados.")
            elif theme == "dark":
                self.theme_desc.set("Tema oscuro para reducir la fatiga visual en entornos con poca luz.")
            else:  # light
                self.theme_desc.set("Tema claro clásico con contraste óptimo.")
        
        # Vincular función al cambio de tema
        self.theme_var.trace_add("write", update_theme_desc)
        # Inicializar descripción
        update_theme_desc()
        
        # Botones
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X)
        
        ttk.Button(button_frame, text="Cancelar", command=self.on_cancel).pack(side=tk.RIGHT)
        ttk.Button(button_frame, text="Guardar", command=self.on_save).pack(side=tk.RIGHT, padx=(0, 10))
        ttk.Button(button_frame, text="Restaurar valores predeterminados", command=self.on_reset).pack(side=tk.LEFT)
    
    def on_save(self):
        """
        Guarda la configuración y cierra el diálogo.
        """
        try:
            # Validar valores
            max_size = int(self.max_size_var.get())
            if max_size <= 0:
                raise ValueError("El tamaño máximo debe ser mayor que cero.")
            
            # Actualizar configuración
            self.config.set("model", self.model_var.get())
            self.config.set("alpha_matting", self.alpha_matting_var.get())
            self.config.set("alpha_matting_foreground_threshold", self.fg_threshold_var.get())
            self.config.set("alpha_matting_background_threshold", self.bg_threshold_var.get())
            self.config.set("alpha_matting_erode_size", self.erode_size_var.get())
            self.config.set("post_process_mask", self.post_process_var.get())
            self.config.set("max_size", max_size)
            self.config.set("theme", self.theme_var.get())
            
            self.result = True
            self.dialog.destroy()
        except ValueError as e:
            messagebox.showerror("Error", str(e))
    
    def on_cancel(self):
        """
        Cierra el diálogo sin guardar.
        """
        self.result = False
        self.dialog.destroy()
    
    def on_reset(self):
        """
        Restaura los valores predeterminados.
        """
        if messagebox.askyesno("Confirmar", "¿Estás seguro de que deseas restaurar los valores predeterminados?"):
            # Restaurar valores
            self.model_var.set(Config.DEFAULT_CONFIG["model"])
            self.alpha_matting_var.set(Config.DEFAULT_CONFIG["alpha_matting"])
            self.fg_threshold_var.set(Config.DEFAULT_CONFIG["alpha_matting_foreground_threshold"])
            self.bg_threshold_var.set(Config.DEFAULT_CONFIG["alpha_matting_background_threshold"])
            self.erode_size_var.set(Config.DEFAULT_CONFIG["alpha_matting_erode_size"])
            self.post_process_var.set(Config.DEFAULT_CONFIG["post_process_mask"])
            self.max_size_var.set(Config.DEFAULT_CONFIG["max_size"])
            self.theme_var.set(Config.DEFAULT_CONFIG["theme"])