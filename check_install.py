"""
check_install.py — Проверка установки всех зависимостей.
Запуск: python check_install.py
"""

import sys

OK    = "  ✅"
FAIL  = "  ❌"
WARN  = "  ⚠️ "

print("=" * 55)
print("  Invoice OCR Agent — Проверка установки")
print("=" * 55)

errors = 0

# Python version
major, minor = sys.version_info[:2]
if major == 3 and minor >= 10:
    print(f"{OK} Python {major}.{minor}")
else:
    print(f"{FAIL} Python {major}.{minor} — нужна версия 3.10+")
    errors += 1

# Streamlit
try:
    import streamlit
    print(f"{OK} streamlit {streamlit.__version__}")
except ImportError:
    print(f"{FAIL} streamlit — не установлен (pip install streamlit)")
    errors += 1

# PyPDF2
try:
    import PyPDF2
    print(f"{OK} PyPDF2")
except ImportError:
    print(f"{FAIL} PyPDF2 — не установлен (pip install PyPDF2)")
    errors += 1

# OpenCV
try:
    import cv2
    print(f"{OK} opencv-python {cv2.__version__}")
except ImportError:
    print(f"{FAIL} opencv-python — не установлен (pip install opencv-python)")
    errors += 1

# Pillow
try:
    from PIL import Image
    import PIL
    print(f"{OK} Pillow {PIL.__version__}")
except ImportError:
    print(f"{FAIL} Pillow — не установлен (pip install Pillow)")
    errors += 1

# pytesseract
try:
    import pytesseract
    ver = pytesseract.get_tesseract_version()
    print(f"{OK} pytesseract — Tesseract {ver}")
except Exception:
    print(f"{WARN} pytesseract установлен, но Tesseract OCR не найден в PATH")
    print("       Скачайте: https://github.com/UB-Mannheim/tesseract/wiki")
    errors += 1

# spaCy
try:
    import spacy
    print(f"{OK} spaCy {spacy.__version__}")
    try:
        nlp = spacy.load("en_core_web_sm")
        print(f"{OK} spaCy модель en_core_web_sm загружена")
    except OSError:
        print(f"{WARN} spaCy модель не найдена — выполните: python -m spacy download en_core_web_sm")
        errors += 1
except ImportError:
    print(f"{FAIL} spaCy — не установлен (pip install spacy)")
    errors += 1

# SQLAlchemy
try:
    import sqlalchemy
    print(f"{OK} SQLAlchemy {sqlalchemy.__version__}")
except ImportError:
    print(f"{FAIL} SQLAlchemy — не установлен (pip install SQLAlchemy)")
    errors += 1

# pandas
try:
    import pandas
    print(f"{OK} pandas {pandas.__version__}")
except ImportError:
    print(f"{FAIL} pandas — не установлен (pip install pandas)")
    errors += 1

# numpy
try:
    import numpy
    print(f"{OK} numpy {numpy.__version__}")
except ImportError:
    print(f"{FAIL} numpy — не установлен (pip install numpy)")
    errors += 1

print("=" * 55)
if errors == 0:
    print("  🎉 Всё готово! Запустите: streamlit run app.py")
else:
    print(f"  ⚠️  Найдено проблем: {errors}. Исправьте и запустите снова.")
print("=" * 55)
