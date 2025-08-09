#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Quitar Fondo - Aplicación para quitar el fondo de imágenes

Este script inicia la aplicación principal.
"""

import os
import sys
import tkinter as tk
import traceback
import logging
from datetime import datetime

# Configurar logging
log_dir = os.path.join(os.path.expanduser("~"), ".quitar_fondo", "logs")
os.makedirs(log_dir, exist_ok=True)
log_file = os.path.join(log_dir, f"quitar_fondo_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log")

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(log_file),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger("quitar_fondo")

def check_dependencies():
    """
    Verifica que todas las dependencias estén instaladas.
    """
    try:
        import PIL
        import numpy
        import rembg
        return True
    except ImportError as e:
        logger.error(f"Error al importar dependencias: {e}")
        return False

def show_error_dialog(error_message):
    """
    Muestra un diálogo de error.
    """
    root = tk.Tk()
    root.withdraw()
    
    error_window = tk.Toplevel(root)
    error_window.title("Error al iniciar Quitar Fondo")
    error_window.geometry("600x400")
    error_window.resizable(True, True)
    
    # Centrar ventana
    error_window.update_idletasks()
    width = error_window.winfo_width()
    height = error_window.winfo_height()
    x = (error_window.winfo_screenwidth() // 2) - (width // 2)
    y = (error_window.winfo_screenheight() // 2) - (height // 2)
    error_window.geometry('{}x{}+{}+{}'.format(width, height, x, y))
    
    # Título
    tk.Label(
        error_window, 
        text="Error al iniciar la aplicación", 
        font=("Helvetica", 16, "bold"),
        fg="#d32f2f"
    ).pack(pady=(20, 10))
    
    # Mensaje
    tk.Label(
        error_window, 
        text="Se ha producido un error al iniciar la aplicación:", 
        font=("Helvetica", 12)
    ).pack(pady=(0, 10))
    
    # Frame para el mensaje de error
    error_frame = tk.Frame(error_window, bd=1, relief=tk.SUNKEN)
    error_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=(0, 20))
    
    # Texto de error
    error_text = tk.Text(error_frame, wrap=tk.WORD, bg="#f5f5f5", height=10)
    error_text.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
    error_text.insert(tk.END, error_message)
    error_text.config(state=tk.DISABLED)
    
    # Scrollbar
    scrollbar = tk.Scrollbar(error_text)
    scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
    error_text.config(yscrollcommand=scrollbar.set)
    scrollbar.config(command=error_text.yview)
    
    # Instrucciones
    tk.Label(
        error_window, 
        text="Por favor, asegúrate de que todas las dependencias estén instaladas:", 
        font=("Helvetica", 12)
    ).pack(pady=(0, 10))
    
    tk.Label(
        error_window, 
        text="pip install -r requirements.txt", 
        font=("Courier", 12),
        bg="#f5f5f5",
        relief=tk.GROOVE,
        padx=10,
        pady=5
    ).pack(pady=(0, 20))
    
    # Botón para cerrar
    tk.Button(
        error_window,
        text="Cerrar",
        command=lambda: sys.exit(1),
        font=("Helvetica", 12),
        bg="#d32f2f",
        fg="white",
        padx=20,
        pady=5
    ).pack(pady=(0, 20))
    
    error_window.protocol("WM_DELETE_WINDOW", lambda: sys.exit(1))
    root.mainloop()

def resource_path(relative_path):
    """
    Obtiene la ruta absoluta a un recurso, funciona tanto para desarrollo como para PyInstaller.
    """
    try:
        # PyInstaller crea un directorio temporal y almacena la ruta en _MEIPASS
        base_path = getattr(sys, '_MEIPASS', os.path.dirname(os.path.abspath(__file__)))
        return os.path.join(base_path, relative_path)
    except Exception:
        return os.path.join(os.path.dirname(os.path.abspath(__file__)), relative_path)

def main():
    """
    Función principal.
    """
    logger.info("Iniciando aplicación Quitar Fondo")
    
    # Verificar dependencias
    if not check_dependencies():
        error_message = "No se pudieron importar todas las dependencias necesarias.\n"
        error_message += "Por favor, ejecuta 'pip install -r requirements.txt' para instalarlas."
        logger.error(error_message)
        show_error_dialog(error_message)
        return
    
    try:
        # Importar app después de verificar dependencias
        from app import QuitarFondoApp
        
        # Iniciar aplicación
        root = tk.Tk()
        
        # Configurar icono de la aplicación para la ventana y la barra de tareas
        icon_path = resource_path("appIcon.ico")
        if os.path.exists(icon_path):
            try:
                # Establecer icono para la ventana
                root.iconbitmap(icon_path)
                
                # Establecer icono para la barra de tareas (Windows)
                if os.name == 'nt':
                    try:
                        import ctypes
                        myappid = 'quitarfondo.app.1.1'  # ID arbitrario
                        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(myappid)
                    except Exception as e:
                        logger.warning(f"No se pudo establecer el icono en la barra de tareas: {e}")
                
                logger.info(f"Icono cargado desde: {icon_path}")
            except Exception as e:
                logger.warning(f"No se pudo cargar el icono: {e}")
        else:
            logger.warning(f"No se encontró el archivo de icono en: {icon_path}")
        
        app = QuitarFondoApp(root)
        root.mainloop()
        
    except Exception as e:
        error_message = f"Error al iniciar la aplicación: {str(e)}\n\n"
        error_message += traceback.format_exc()
        logger.error(error_message)
        show_error_dialog(error_message)

if __name__ == "__main__":
    main()