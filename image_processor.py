import numpy as np
from PIL import Image
from rembg import remove
import time

class ImageProcessor:
    """
    Clase para procesar imágenes y quitar fondos utilizando la biblioteca rembg.
    """
    
    @staticmethod
    def remove_background(input_image, model_name="u2net"):
        """
        Quita el fondo de una imagen utilizando el modelo especificado.
        
        Args:
            input_image (PIL.Image): La imagen de entrada.
            model_name (str): El nombre del modelo a utilizar (default: "u2net").
            
        Returns:
            tuple: (PIL.Image con fondo transparente, tiempo de procesamiento)
        """
        # Registrar tiempo de inicio
        start_time = time.time()
        
        # Convertir imagen PIL a array numpy
        img_array = np.array(input_image)
        
        # Quitar fondo
        result_array = remove(img_array, alpha_matting=True, alpha_matting_foreground_threshold=240)
        
        # Convertir resultado a imagen PIL
        result_image = Image.fromarray(result_array)
        
        # Calcular tiempo de procesamiento
        processing_time = time.time() - start_time
        
        return result_image, processing_time
    
    @staticmethod
    def resize_image(image, max_size=(1200, 1200)):
        """
        Redimensiona una imagen manteniendo su relación de aspecto.
        
        Args:
            image (PIL.Image): La imagen a redimensionar.
            max_size (tuple): El tamaño máximo (ancho, alto).
            
        Returns:
            PIL.Image: La imagen redimensionada.
        """
        width, height = image.size
        ratio = min(max_size[0] / width, max_size[1] / height)
        
        # Solo redimensionar si la imagen es más grande que max_size
        if ratio < 1:
            new_width = int(width * ratio)
            new_height = int(height * ratio)
            return image.resize((new_width, new_height), Image.LANCZOS)
        
        return image
    
    @staticmethod
    def enhance_transparency(image, threshold=240):
        """
        Mejora la transparencia de una imagen con canal alfa.
        
        Args:
            image (PIL.Image): La imagen con canal alfa.
            threshold (int): Umbral para determinar transparencia (0-255).
            
        Returns:
            PIL.Image: Imagen con transparencia mejorada.
        """
        if image.mode != 'RGBA':
            return image
        
        # Obtener datos de la imagen
        data = np.array(image)
        
        # Aplicar umbral al canal alfa
        r, g, b, a = data.T
        
        # Crear una máscara donde los píxeles son casi blancos
        white_areas = (r > threshold) & (g > threshold) & (b > threshold)
        
        # Hacer completamente transparentes esas áreas
        data[..., 3][white_areas.T] = 0
        
        return Image.fromarray(data)