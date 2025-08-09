@echo off
echo ===================================================
echo           Iniciando Quitar Fondo
echo ===================================================

:: Verificar si Python está instalado
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: Python no está instalado o no está en el PATH.
    echo Por favor, instale Python desde https://www.python.org/downloads/
    pause
    exit /b 1
)

:: Activar entorno virtual si existe
if exist venv\Scripts\activate.bat (
    echo Activando entorno virtual...
    call venv\Scripts\activate.bat
) else (
    echo Verificando dependencias...
    pip install -r requirements.txt >nul 2>&1
)

:: Iniciar la aplicación
echo Iniciando aplicación...
python run.py

:: Si hay un error, mostrar mensaje
if %errorlevel% neq 0 (
    echo.
    echo Ha ocurrido un error al ejecutar la aplicación.
    echo Verifique que todas las dependencias estén instaladas.
    pause
)

echo.
echo Aplicación cerrada.
pause