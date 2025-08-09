# Quitar Fondo

Una aplicación en Python para quitar el fondo de imágenes con resultados excelentes.

## Características

- Interfaz gráfica moderna y fácil de usar
- Procesamiento de imágenes de alta calidad
- Soporte para múltiples formatos de imagen (JPG, PNG, etc.)
- Capacidad para guardar imágenes con fondo transparente
- Temas visuales personalizables (moderno, claro, oscuro)
- Instalador para Windows

## Requisitos

- Python 3.8 o superior
- Bibliotecas requeridas (instalables mediante `pip install -r requirements.txt`):
  - rembg
  - Pillow
  - numpy
  - tkinter

## Instalación

### Opción 1: Instalación directa

1. Clona este repositorio o descarga los archivos
2. Instala las dependencias:

```
pip install -r requirements.txt
```

### Opción 2: Usando entorno virtual (recomendado)

1. Clona este repositorio o descarga los archivos
2. Ejecuta el script para crear un entorno virtual:

```
crear_entorno.bat
```

Este script creará un entorno virtual en la carpeta `venv`, instalará todas las dependencias necesarias y configurará todo para que puedas usar la aplicación.

## Uso

### Opción 1: Ejecución directa

Ejecuta el archivo principal:

```
python run.py
```

O simplemente haz doble clic en el archivo `Iniciar_Quitar_Fondo.bat`.

### Opción 2: Ejecución con entorno virtual

Si has configurado un entorno virtual, puedes iniciar la aplicación con:

```
Iniciar_Con_Entorno.bat
```

Luego, sigue estos pasos en la interfaz gráfica:
1. Haz clic en "Abrir imagen" para seleccionar una imagen
2. Espera a que se procese la imagen
3. Haz clic en "Guardar" para guardar la imagen sin fondo

## Creación del Instalador

Si deseas crear tu propio instalador para la aplicación:

1. Ejecuta `crear_ejecutable.bat` para generar el ejecutable
2. Ejecuta `crear_instalador.bat` para crear el instalador

Consulta `INSTRUCCIONES_INSTALADOR.md` para más detalles.

## Licencia

Este proyecto está bajo la Licencia MIT.