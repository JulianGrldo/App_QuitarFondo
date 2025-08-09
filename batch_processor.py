import os
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import threading
import time
from PIL import Image
import queue

from image_processor import ImageProcessor
from config import Config

class BatchProcessor:
    """
    Clase para procesar múltiples imágenes en lote.
    """
    def __init__(self, parent):
        self.parent = parent
        self.config = Config()
        self.queue = queue.Queue()
        self.processing = False
        self.stop_processing = False
        self.processed_count = 0
        self.total_count = 0
        self.current_file = ""
        
        # Crear ventana de diálogo
        self.dialog = tk.Toplevel(parent)
        self.dialog.title("Procesamiento por Lotes")
        self.dialog.geometry("600x500")
        self.dialog.resizable(True, True)
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        # Centrar en la pantalla
        self.center_window()
        
        # Crear widgets
        self.create_widgets()
        
        # Hacer modal
        self.dialog.protocol("WM_DELETE_WINDOW", self.on_close)
    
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
        # Tema
        theme = self.config.get("theme", "light")
        if theme == "dark":
            bg_color = "#333333"
            fg_color = "#ffffff"
        else:  # light
            bg_color = "#f0f0f0"
            fg_color = "#333333"
        
        # Frame principal
        main_frame = tk.Frame(self.dialog, bg=bg_color)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Título
        title_label = tk.Label(
            main_frame, 
            text="Procesamiento por Lotes", 
            font=("Helvetica", 18, "bold"),
            bg=bg_color,
            fg=fg_color
        )
        title_label.pack(pady=(0, 20))
        
        # Frame para selección de archivos
        file_frame = tk.LabelFrame(main_frame, text="Selección de Archivos", font=("Helvetica", 12), bg=bg_color, fg=fg_color)
        file_frame.pack(fill=tk.X, pady=(0, 10))
        
        # Frame para entrada
        input_frame = tk.Frame(file_frame, bg=bg_color)
        input_frame.pack(fill=tk.X, padx=10, pady=10)
        
        # Etiqueta y entrada para carpeta de entrada
        tk.Label(input_frame, text="Carpeta de entrada:", bg=bg_color, fg=fg_color).grid(row=0, column=0, sticky=tk.W, pady=5)
        
        self.input_var = tk.StringVar()
        input_entry = tk.Entry(input_frame, textvariable=self.input_var, width=40)
        input_entry.grid(row=0, column=1, sticky=tk.W+tk.E, padx=(10, 10), pady=5)
        
        input_button = tk.Button(
            input_frame,
            text="Examinar",
            command=self.select_input_folder,
            bg="#4CAF50",
            fg="white",
            padx=10
        )
        input_button.grid(row=0, column=2, pady=5)
        
        # Etiqueta y entrada para carpeta de salida
        tk.Label(input_frame, text="Carpeta de salida:", bg=bg_color, fg=fg_color).grid(row=1, column=0, sticky=tk.W, pady=5)
        
        self.output_var = tk.StringVar()
        output_entry = tk.Entry(input_frame, textvariable=self.output_var, width=40)
        output_entry.grid(row=1, column=1, sticky=tk.W+tk.E, padx=(10, 10), pady=5)
        
        output_button = tk.Button(
            input_frame,
            text="Examinar",
            command=self.select_output_folder,
            bg="#4CAF50",
            fg="white",
            padx=10
        )
        output_button.grid(row=1, column=2, pady=5)
        
        # Configurar grid
        input_frame.columnconfigure(1, weight=1)
        
        # Frame para opciones
        options_frame = tk.LabelFrame(main_frame, text="Opciones", font=("Helvetica", 12), bg=bg_color, fg=fg_color)
        options_frame.pack(fill=tk.X, pady=(0, 10))
        
        # Opciones internas
        options_inner_frame = tk.Frame(options_frame, bg=bg_color)
        options_inner_frame.pack(fill=tk.X, padx=10, pady=10)
        
        # Opción para mantener estructura de carpetas
        self.keep_structure_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(
            options_inner_frame, 
            text="Mantener estructura de carpetas", 
            variable=self.keep_structure_var
        ).grid(row=0, column=0, sticky=tk.W, pady=5)
        
        # Opción para sobrescribir archivos existentes
        self.overwrite_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(
            options_inner_frame, 
            text="Sobrescribir archivos existentes", 
            variable=self.overwrite_var
        ).grid(row=1, column=0, sticky=tk.W, pady=5)
        
        # Frame para lista de archivos
        files_frame = tk.LabelFrame(main_frame, text="Archivos a Procesar", font=("Helvetica", 12), bg=bg_color, fg=fg_color)
        files_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        # Lista de archivos
        self.files_listbox = tk.Listbox(files_frame, selectmode=tk.EXTENDED, bg="white", fg="black")
        self.files_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Scrollbar para lista de archivos
        scrollbar = ttk.Scrollbar(files_frame, orient=tk.VERTICAL, command=self.files_listbox.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y, padx=(0, 10), pady=10)
        self.files_listbox.config(yscrollcommand=scrollbar.set)
        
        # Frame para progreso
        progress_frame = tk.Frame(main_frame, bg=bg_color)
        progress_frame.pack(fill=tk.X, pady=(0, 10))
        
        # Etiqueta de progreso
        self.progress_label = tk.Label(
            progress_frame, 
            text="Listo para procesar", 
            font=("Helvetica", 10),
            bg=bg_color,
            fg=fg_color,
            anchor="w"
        )
        self.progress_label.pack(fill=tk.X)
        
        # Barra de progreso
        self.progress_bar = ttk.Progressbar(
            progress_frame, 
            orient=tk.HORIZONTAL, 
            length=100, 
            mode='determinate'
        )
        self.progress_bar.pack(fill=tk.X, pady=(5, 0))
        
        # Frame para botones
        button_frame = tk.Frame(main_frame, bg=bg_color)
        button_frame.pack(fill=tk.X, pady=(10, 0))
        
        # Botón para iniciar procesamiento
        self.start_button = tk.Button(
            button_frame,
            text="Iniciar Procesamiento",
            command=self.start_processing,
            font=("Helvetica", 12),
            bg="#2196F3",
            fg="white",
            padx=15,
            pady=8,
            relief=tk.RAISED,
            cursor="hand2"
        )
        self.start_button.pack(side=tk.LEFT)
        
        # Botón para detener procesamiento
        self.stop_button = tk.Button(
            button_frame,
            text="Detener",
            command=self.stop_processing_batch,
            font=("Helvetica", 12),
            bg="#F44336",
            fg="white",
            padx=15,
            pady=8,
            relief=tk.RAISED,
            cursor="hand2",
            state=tk.DISABLED
        )
        self.stop_button.pack(side=tk.LEFT, padx=(10, 0))
        
        # Botón para cerrar
        self.close_button = tk.Button(
            button_frame,
            text="Cerrar",
            command=self.on_close,
            font=("Helvetica", 12),
            bg="#9E9E9E",
            fg="white",
            padx=15,
            pady=8,
            relief=tk.RAISED,
            cursor="hand2"
        )
        self.close_button.pack(side=tk.RIGHT)
    
    def select_input_folder(self):
        """
        Selecciona la carpeta de entrada.
        """
        initial_dir = self.config.get("last_input_dir", os.path.expanduser("~"))
        folder = filedialog.askdirectory(title="Seleccionar Carpeta de Entrada", initialdir=initial_dir)
        if folder:
            self.input_var.set(folder)
            self.config.update_last_dirs(input_dir=folder)
            self.scan_folder(folder)
    
    def select_output_folder(self):
        """
        Selecciona la carpeta de salida.
        """
        initial_dir = self.config.get("last_output_dir", os.path.expanduser("~"))
        folder = filedialog.askdirectory(title="Seleccionar Carpeta de Salida", initialdir=initial_dir)
        if folder:
            self.output_var.set(folder)
            self.config.update_last_dirs(output_dir=folder)
    
    def scan_folder(self, folder):
        """
        Escanea la carpeta en busca de imágenes.
        """
        self.files_listbox.delete(0, tk.END)
        self.progress_label.config(text="Escaneando carpeta...")
        
        # Iniciar escaneo en un hilo separado
        thread = threading.Thread(target=self._scan_folder_thread, args=(folder,))
        thread.daemon = True
        thread.start()
    
    def _scan_folder_thread(self, folder):
        """
        Hilo para escanear la carpeta.
        """
        image_extensions = (".jpg", ".jpeg", ".png", ".bmp")
        image_files = []
        
        # Recorrer carpeta y subcarpetas
        for root, _, files in os.walk(folder):
            for file in files:
                if file.lower().endswith(image_extensions):
                    image_files.append(os.path.join(root, file))
        
        # Actualizar interfaz en el hilo principal
        self.dialog.after(0, self._update_file_list, image_files)
    
    def _update_file_list(self, files):
        """
        Actualiza la lista de archivos en la interfaz.
        """
        for file in files:
            self.files_listbox.insert(tk.END, file)
        
        count = self.files_listbox.size()
        self.progress_label.config(text=f"Se encontraron {count} imágenes")
    
    def start_processing(self):
        """
        Inicia el procesamiento por lotes.
        """
        if self.processing:
            return
        
        # Verificar carpeta de entrada
        input_folder = self.input_var.get()
        if not input_folder or not os.path.isdir(input_folder):
            messagebox.showerror("Error", "Por favor, seleccione una carpeta de entrada válida.")
            return
        
        # Verificar carpeta de salida
        output_folder = self.output_var.get()
        if not output_folder or not os.path.isdir(output_folder):
            messagebox.showerror("Error", "Por favor, seleccione una carpeta de salida válida.")
            return
        
        # Verificar archivos
        count = self.files_listbox.size()
        if count == 0:
            messagebox.showerror("Error", "No hay archivos para procesar.")
            return
        
        # Preparar cola de procesamiento
        self.queue = queue.Queue()
        for i in range(count):
            self.queue.put(self.files_listbox.get(i))
        
        # Iniciar procesamiento
        self.processing = True
        self.stop_processing = False
        self.processed_count = 0
        self.total_count = count
        self.progress_bar["value"] = 0
        self.progress_bar["maximum"] = count
        
        # Actualizar interfaz
        self.start_button.config(state=tk.DISABLED)
        self.stop_button.config(state=tk.NORMAL)
        self.progress_label.config(text="Iniciando procesamiento...")
        
        # Iniciar hilo de procesamiento
        thread = threading.Thread(target=self._process_batch)
        thread.daemon = True
        thread.start()
    
    def _process_batch(self):
        """
        Procesa los archivos en lote.
        """
        input_folder = self.input_var.get()
        output_folder = self.output_var.get()
        keep_structure = self.keep_structure_var.get()
        overwrite = self.overwrite_var.get()
        
        while not self.queue.empty() and not self.stop_processing:
            # Obtener siguiente archivo
            file_path = self.queue.get()
            self.current_file = file_path
            
            # Actualizar interfaz
            self.dialog.after(0, self._update_progress, f"Procesando: {os.path.basename(file_path)}")
            
            try:
                # Determinar ruta de salida
                if keep_structure:
                    # Mantener estructura de carpetas
                    rel_path = os.path.relpath(file_path, input_folder)
                    output_path = os.path.join(output_folder, rel_path)
                    # Cambiar extensión a PNG
                    output_path = os.path.splitext(output_path)[0] + ".png"
                else:
                    # Guardar directamente en carpeta de salida
                    output_path = os.path.join(
                        output_folder, 
                        os.path.splitext(os.path.basename(file_path))[0] + ".png"
                    )
                
                # Verificar si el archivo ya existe
                if os.path.exists(output_path) and not overwrite:
                    self.dialog.after(0, self._update_progress, f"Omitiendo (ya existe): {os.path.basename(file_path)}")
                    self.processed_count += 1
                    self.dialog.after(0, self._update_progress_bar)
                    continue
                
                # Crear directorio de salida si no existe
                os.makedirs(os.path.dirname(output_path), exist_ok=True)
                
                # Procesar imagen
                image = Image.open(file_path)
                
                # Redimensionar si es necesario
                max_size = self.config.get("max_size", 1500)
                image = ImageProcessor.resize_image(image, (max_size, max_size))
                
                # Quitar fondo
                result, _ = ImageProcessor.remove_background(image)
                
                # Guardar resultado
                result.save(output_path)
                
                # Actualizar contador
                self.processed_count += 1
                
                # Actualizar barra de progreso
                self.dialog.after(0, self._update_progress_bar)
                
            except Exception as e:
                # Manejar error
                self.dialog.after(0, self._update_progress, f"Error al procesar {os.path.basename(file_path)}: {str(e)}")
                self.processed_count += 1
                self.dialog.after(0, self._update_progress_bar)
        
        # Finalizar procesamiento
        self.dialog.after(0, self._finish_processing)
    
    def _update_progress(self, message):
        """
        Actualiza el mensaje de progreso.
        """
        self.progress_label.config(text=message)
    
    def _update_progress_bar(self):
        """
        Actualiza la barra de progreso.
        """
        self.progress_bar["value"] = self.processed_count
        percentage = int((self.processed_count / self.total_count) * 100)
        self.progress_label.config(text=f"Progreso: {self.processed_count}/{self.total_count} ({percentage}%)")
    
    def _finish_processing(self):
        """
        Finaliza el procesamiento.
        """
        self.processing = False
        self.start_button.config(state=tk.NORMAL)
        self.stop_button.config(state=tk.DISABLED)
        
        if self.stop_processing:
            self.progress_label.config(text=f"Procesamiento detenido. Se procesaron {self.processed_count} de {self.total_count} imágenes.")
        else:
            self.progress_label.config(text=f"Procesamiento completado. Se procesaron {self.processed_count} imágenes.")
            messagebox.showinfo("Completado", f"Se han procesado {self.processed_count} imágenes correctamente.")
    
    def stop_processing_batch(self):
        """
        Detiene el procesamiento por lotes.
        """
        if self.processing:
            self.stop_processing = True
            self.progress_label.config(text="Deteniendo procesamiento...")
            self.stop_button.config(state=tk.DISABLED)
    
    def on_close(self):
        """
        Cierra el diálogo.
        """
        if self.processing:
            if messagebox.askyesno("Confirmar", "Hay un procesamiento en curso. ¿Desea detenerlo y cerrar?"):
                self.stop_processing = True
                self.dialog.destroy()
        else:
            self.dialog.destroy()