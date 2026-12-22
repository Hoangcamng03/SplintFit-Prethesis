@echo off
chcp 65001 >nul
title SplintFit Studio Desktop v6.0
cd /d "%~dp0"

echo ============================================================
echo   SplintFit Studio Desktop v6.0 (Biomedical Engineering)
echo ============================================================

REM 1. Use local project virtual environment if already installed
if not exist "%~dp0.venv\Scripts\pythonw.exe" goto find_py
start "" "%~dp0.venv\Scripts\pythonw.exe" "%~dp0desktop\main_window.py"
exit /b 0

:find_py
REM 2. Find an existing Python 3 installation (Windows py launcher or PATH)
set "SYS_PY="
where py >nul 2>&1
if errorlevel 1 goto try_python
for /f "delims=" %%i in ('py -3 -c "import sys; print(sys.executable)" 2^>nul') do set "SYS_PY=%%i"
if defined SYS_PY goto check_deps

:try_python
where python >nul 2>&1
if errorlevel 1 goto try_default_path
for /f "delims=" %%i in ('python -c "import sys; print(sys.executable)" 2^>nul') do set "SYS_PY=%%i"
if defined SYS_PY goto check_deps

:try_default_path
if exist "C:\Users\%USERNAME%\AppData\Local\Programs\Python\Python312\python.exe" set "SYS_PY=C:\Users\%USERNAME%\AppData\Local\Programs\Python\Python312\python.exe"
if defined SYS_PY goto check_deps

echo [LOI] Khong tim thay Python 3 tren may tinh nay.
echo Vui long cai Python 3.10 - 3.12 tai https://www.python.org/downloads/
echo (Nho tich o "Add Python to PATH" khi cai dat).
pause
exit /b 1

:check_deps
REM 3. Check if dependencies are already available in system Python
"%SYS_PY%" -c "import PyQt6, pyvista, pyvistaqt, scipy, numpy, shapely" >nul 2>&1
if errorlevel 1 goto setup_venv
"%SYS_PY%" "%~dp0desktop\main_window.py"
exit /b 0

:setup_venv
REM 4. Auto-create .venv and install dependencies cleanly (first run only)
echo [1/2] Dang tao moi truong ao (.venv) cho lan chay dau tien...
"%SYS_PY%" -m venv "%~dp0.venv"
if errorlevel 1 (
    echo [LOI] Khong the tao moi truong ao .venv.
    pause
    exit /b 1
)

echo [2/2] Dang cai dat cac thu vien can thiet (PyQt6, PyVista, SciPy)...
"%~dp0.venv\Scripts\python.exe" -m pip install --upgrade pip
"%~dp0.venv\Scripts\python.exe" -m pip install -r "%~dp0requirements.txt"
if errorlevel 1 (
    echo [LOI] Cai dat thu vien that bai. Kiem tra ket noi Internet va thu lai.
    pause
    exit /b 1
)

echo [XONG] Dang mo SplintFit Studio v6.0...
start "" "%~dp0.venv\Scripts\pythonw.exe" "%~dp0desktop\main_window.py"
exit /b 0
