@echo off
REM Activate Virtual Environment
REM Usage: activate.bat

if exist "venv\Scripts\activate.bat" (
    call venv\Scripts\activate.bat
    echo.
    echo [OK] Virtual environment activated!
    echo.
    echo To deactivate: deactivate
    echo.
) else (
    echo.
    echo [ERROR] Virtual environment not found!
    echo Run setup first: powershell -ExecutionPolicy Bypass -File setup.ps1
    echo.
)
