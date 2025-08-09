@echo off
echo ===================================================
echo Creando ejecutable e instalador para Quitar Fondo
echo ===================================================

:: Verificar si Python está instalado
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: Python no está instalado o no está en el PATH.
    echo Por favor, instale Python desde https://www.python.org/downloads/
    pause
    exit /b 1
)

:: Verificar si PyInstaller está instalado
pip show pyinstaller >nul 2>&1
if %errorlevel% neq 0 (
    echo PyInstaller no está instalado. Instalando...
    pip install pyinstaller
    if %errorlevel% neq 0 (
        echo ERROR: No se pudo instalar PyInstaller.
        pause
        exit /b 1
    )
)

:: Activar entorno virtual si existe
if exist venv\Scripts\activate.bat (
    echo Activando entorno virtual...
    call venv\Scripts\activate.bat
)

:: Crear el ejecutable
echo.
echo PASO 1: Creando ejecutable (esto puede tardar unos minutos)...
echo.
pyinstaller --name="Quitar Fondo" --onefile --windowed --icon=appIcon.ico --add-data="appIcon.ico;." run.py

if %errorlevel% neq 0 (
    echo ERROR: No se pudo crear el ejecutable.
    pause
    exit /b 1
)

echo Ejecutable creado correctamente!

:: Verificar si Inno Setup está instalado
set "INNO_COMPILER="

:: Comprobar ubicaciones comunes de instalación de Inno Setup
if exist "%ProgramFiles(x86)%\Inno Setup 6\ISCC.exe" (
    set "INNO_COMPILER=%ProgramFiles(x86)%\Inno Setup 6\ISCC.exe"
) else if exist "%ProgramFiles%\Inno Setup 6\ISCC.exe" (
    set "INNO_COMPILER=%ProgramFiles%\Inno Setup 6\ISCC.exe"
) else if exist "%ProgramFiles(x86)%\Inno Setup 5\ISCC.exe" (
    set "INNO_COMPILER=%ProgramFiles(x86)%\Inno Setup 5\ISCC.exe"
) else if exist "%ProgramFiles%\Inno Setup 5\ISCC.exe" (
    set "INNO_COMPILER=%ProgramFiles%\Inno Setup 5\ISCC.exe"
) else (
    where /q iscc
    if %errorlevel% neq 0 (
        echo ERROR: Inno Setup no está instalado o no se pudo encontrar.
        echo Por favor, instale Inno Setup desde https://jrsoftware.org/isdl.php
        echo.
        echo Después de instalar, ejecute este script nuevamente.
        pause
        exit /b 1
    ) else (
        set "INNO_COMPILER=iscc"
    )
)

echo Usando Inno Setup: %INNO_COMPILER%

:: Crear directorio para el instalador si no existe
if not exist instalador (
    mkdir instalador
)

:: Crear el instalador
echo.
echo PASO 2: Creando instalador (esto puede tardar unos minutos)...
echo.
"%INNO_COMPILER%" instalador.iss

if %errorlevel% neq 0 (
    echo ERROR: No se pudo crear el instalador.
    pause
    exit /b 1
) else (
    echo.
    echo ===================================================
    echo PROYECTO COMPLETADO EXITOSAMENTE!
    echo.
    echo - Ejecutable: dist\"Quitar Fondo.exe"
    echo - Instalador: instalador\QuitarFondo_Setup.exe
    echo ===================================================
)

pause