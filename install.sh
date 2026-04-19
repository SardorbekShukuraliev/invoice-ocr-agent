#!/bin/bash
echo "============================================================"
echo "  Invoice OCR Agent — Установка (macOS / Linux)"
echo "============================================================"

# Python
python3 --version >/dev/null 2>&1 || { echo "[ОШИБКА] Python3 не найден"; exit 1; }
echo "[OK] Python найден"

# pip-пакеты
echo ""
echo "[1/3] Устанавливаем Python-пакеты..."
pip3 install -r requirements.txt || { echo "[ОШИБКА] pip install не удался"; exit 1; }

# spaCy модель
echo ""
echo "[2/3] Загружаем spaCy модель..."
python3 -m spacy download en_core_web_sm || echo "[ПРЕДУПРЕЖДЕНИЕ] spaCy модель не загружена"

# Tesseract
echo ""
echo "[3/3] Проверяем Tesseract..."
if command -v tesseract &>/dev/null; then
    echo "[OK] Tesseract найден: $(tesseract --version | head -1)"
else
    echo "[!] Tesseract не установлен."
    if [[ "$OSTYPE" == "darwin"* ]]; then
        echo "    Установите командой: brew install tesseract tesseract-lang"
    else
        echo "    Установите командой: sudo apt install tesseract-ocr tesseract-ocr-rus"
    fi
fi

echo ""
echo "============================================================"
echo "  Готово! Запуск: bash run.sh   или   streamlit run app.py"
echo "============================================================"
