@echo off
setlocal
cd /d "%~dp0"

set "PY="
if exist "%~dp0..\nx2android\.venv\Scripts\python.exe" set "PY=%~dp0..\nx2android\.venv\Scripts\python.exe"
if not defined PY if exist "%~dp0work\nx2android\.venv\Scripts\python.exe" set "PY=%~dp0work\nx2android\.venv\Scripts\python.exe"
if not defined PY if exist "%LOCALAPPDATA%\Programs\Python\Python312\python.exe" set "PY=%LOCALAPPDATA%\Programs\Python\Python312\python.exe"
if not defined PY if exist "%LOCALAPPDATA%\Programs\Python\Python313\python.exe" set "PY=%LOCALAPPDATA%\Programs\Python\Python313\python.exe"
if not defined PY if exist "%LOCALAPPDATA%\Programs\Python\Python311\python.exe" set "PY=%LOCALAPPDATA%\Programs\Python\Python311\python.exe"

if defined PY (
    "%PY%" "%~dp0porter_gui.py" %*
    exit /b %ERRORLEVEL%
)

where py >nul 2>nul
if %ERRORLEVEL%==0 (
    py -3 "%~dp0porter_gui.py" %*
    exit /b %ERRORLEVEL%
)

python "%~dp0porter_gui.py" %*
if %ERRORLEVEL% NEQ 0 (
    echo.
    echo Python 3.11+ was not found. Install Python 3.12 from https://www.python.org/downloads/
    pause
)
