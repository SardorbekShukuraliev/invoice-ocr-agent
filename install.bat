@echo off
chcp 65001 >nul
echo ============================================================
echo   Invoice OCR Agent — Dependency Installation (Windows)
echo ============================================================
echo.

REM Check Python
python --version >nul 2>&1
IF ERRORLEVEL 1 (
    echo [ERROR] Python not found! Install Python 3.10 from https://python.org
    pause
    exit /b 1
)
echo [OK] Python found

REM Install pip packages
echo.
echo [1/3] Installing Python packages...
pip install -r requirements.txt
IF ERRORLEVEL 1 (
    echo [ERROR] Failed to install packages
    pause
    exit /b 1
)
echo [OK] Packages installed

REM Download spaCy model
echo.
echo [2/3] Downloading spaCy model (en_core_web_sm)...
python -m spacy download en_core_web_sm
IF ERRORLEVEL 1 (
    echo [WARNING] spaCy model not downloaded. NER will be disabled.
)
echo [OK] spaCy model ready

REM Check Tesseract
echo.
echo [3/3] Checking Tesseract OCR...
tesseract --version >nul 2>&1
IF ERRORLEVEL 1 (
    echo.
    echo ============================================================
    echo   [!] Tesseract not installed!
    echo   Download installer:
    echo   https://github.com/UB-Mannheim/tesseract/wiki
    echo   Version: tesseract-ocr-w64-setup-5.x.x.exe
    echo   After installation restart this bat file or
    echo   add Tesseract to PATH manually.
    echo ============================================================
    echo.
) ELSE (
    echo [OK] Tesseract found
)

echo.
echo ============================================================
echo   Installation finished!
echo   To run the app execute: run.bat
echo ============================================================
pause
