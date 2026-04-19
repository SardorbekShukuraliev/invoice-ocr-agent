"""
extractor.py
Извлечение текста и данных из PDF / изображений.
Технологии: PyPDF2, OpenCV, pytesseract, spaCy, Regex
"""

import re
import io
import os
import subprocess
from pathlib import Path

import numpy as np
import cv2
import PyPDF2
import pytesseract
from PIL import Image


# ═══════════════════════════════════════════════════════════════════════════════
# АВТОПОИСК TESSERACT — не нужно вручную прописывать PATH
# ═══════════════════════════════════════════════════════════════════════════════

def _find_tesseract() -> str | None:
    """
    Ищет tesseract.exe несколькими способами и возвращает полный путь.
    Работает автоматически — пользователь ничего не настраивает вручную.
    """

    # 1. Файл .tesseract_path (записывается скриптом find_tesseract.py)
    path_file = Path(".tesseract_path")
    if path_file.exists():
        p = path_file.read_text(encoding="utf-8").strip()
        if Path(p).exists():
            return p

    # 2. Уже доступен через системный PATH
    try:
        cmd = ["where", "tesseract"] if os.name == "nt" else ["which", "tesseract"]
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=5)
        if result.returncode == 0:
            p = result.stdout.strip().split("\n")[0].strip()
            if Path(p).exists():
                return p
    except Exception:
        pass

    # 3. Стандартные пути установки на Windows
    username = os.environ.get("USERNAME", "")
    candidates_win = [
        r"C:\Program Files\Tesseract-OCR\tesseract.exe",
        r"C:\Program Files (x86)\Tesseract-OCR\tesseract.exe",
        rf"C:\Users\{username}\AppData\Local\Programs\Tesseract-OCR\tesseract.exe",
        rf"C:\Users\{username}\AppData\Local\Tesseract-OCR\tesseract.exe",
        r"C:\Tesseract-OCR\tesseract.exe",
        r"C:\tesseract\tesseract.exe",
        r"D:\Program Files\Tesseract-OCR\tesseract.exe",
        r"D:\Tesseract-OCR\tesseract.exe",
    ]

    # 4. Стандартные пути на Linux / macOS
    candidates_unix = [
        "/usr/bin/tesseract",
        "/usr/local/bin/tesseract",
        "/opt/homebrew/bin/tesseract",
        "/opt/local/bin/tesseract",
    ]

    all_candidates = candidates_win if os.name == "nt" else candidates_unix
    for c in all_candidates:
        if Path(c).exists():
            return c

    return None


# Прописываем путь ДО первого вызова pytesseract
_tess_path = _find_tesseract()
if _tess_path:
    pytesseract.pytesseract.tesseract_cmd = _tess_path


def get_tesseract_status() -> tuple:
    """Возвращает (доступен: bool, информация: str)."""
    if _tess_path:
        try:
            ver = subprocess.run(
                [_tess_path, "--version"],
                capture_output=True, text=True, timeout=5
            )
            ver_line = (ver.stderr or ver.stdout).split("\n")[0]
            return True, f"{ver_line}  |  {_tess_path}"
        except Exception:
            return True, _tess_path
    return False, "Tesseract не найден. Запустите: python find_tesseract.py"


# ─── spaCy (подгружается один раз) ───────────────────────────────────────────
try:
    import spacy
    try:
        nlp = spacy.load("en_core_web_sm")
    except OSError:
        try:
            nlp = spacy.load("ru_core_news_sm")
        except OSError:
            nlp = None
except ImportError:
    nlp = None


# ═══════════════════════════════════════════════════════════════════════════════
# 1. ПРЕДОБРАБОТКА ИЗОБРАЖЕНИЯ (OpenCV)
# ═══════════════════════════════════════════════════════════════════════════════

def preprocess_image(image_bytes: bytes) -> np.ndarray:
    """Улучшает качество изображения перед OCR с помощью OpenCV."""
    nparr = np.frombuffer(image_bytes, np.uint8)
    img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)

    if img is None:
        raise ValueError("OpenCV не смог декодировать изображение")

    h, w = img.shape[:2]
    if max(h, w) < 1000:
        scale = 1000 / max(h, w)
        img = cv2.resize(img, None, fx=scale, fy=scale, interpolation=cv2.INTER_CUBIC)

    gray     = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    denoised = cv2.fastNlMeansDenoising(gray, h=10)
    binary   = cv2.adaptiveThreshold(
        denoised, 255,
        cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
        cv2.THRESH_BINARY, 21, 10
    )
    kernel  = cv2.getStructuringElement(cv2.MORPH_RECT, (1, 1))
    cleaned = cv2.morphologyEx(binary, cv2.MORPH_CLOSE, kernel)
    return cleaned


# ═══════════════════════════════════════════════════════════════════════════════
# 2. ИЗВЛЕЧЕНИЕ ТЕКСТА
# ═══════════════════════════════════════════════════════════════════════════════

def extract_text_from_pdf(pdf_bytes: bytes) -> str:
    """Извлекает текст из PDF с помощью PyPDF2."""
    try:
        reader = PyPDF2.PdfReader(io.BytesIO(pdf_bytes))
        pages_text = []
        for page in reader.pages:
            text = page.extract_text()
            if text:
                pages_text.append(text)
        return "\n".join(pages_text)
    except Exception as e:
        raise RuntimeError(f"Ошибка PyPDF2: {e}")


def extract_text_from_image(image_bytes: bytes) -> str:
    """OpenCV preprocessing → pytesseract OCR."""
    ok, info = get_tesseract_status()
    if not ok:
        raise RuntimeError(
            "Tesseract не найден!\n\n"
            "Запустите в папке проекта:\n"
            "  python find_tesseract.py\n\n"
            "Скрипт автоматически найдёт и сохранит путь к Tesseract."
        )

    processed = preprocess_image(image_bytes)
    pil_img   = Image.fromarray(processed)
    config    = "--oem 3 --psm 6 -l eng+rus"

    try:
        text = pytesseract.image_to_string(pil_img, config=config)
    except pytesseract.TesseractNotFoundError:
        raise RuntimeError(
            "Tesseract установлен, но не запускается.\n"
            "Запустите: python find_tesseract.py"
        )
    return text


# ═══════════════════════════════════════════════════════════════════════════════
# 3. ПАРСИНГ ДАННЫХ (Regex + spaCy NER)
# ═══════════════════════════════════════════════════════════════════════════════

INVOICE_NUMBER_PATTERNS = [
    r'\b(?:Invoice\s*(?:No\.?|Number|#|Num\.?)?|INV|Inv\.?|счёт\s*(?:№|#)?|№)\s*[:\-]?\s*([A-Z0-9][-A-Z0-9_/]{2,20})\b',
    r'\b(INV[-_]?\d{4,}[-_]?\d*)\b',
    r'\b(INVOICE[-_]?\d{4,})\b',
    r'Receipt\s+No[:\s]+([A-Z0-9\-]+)',
    r'RCP[-_]([A-Z0-9\-]+)',
    r'#\s*(\d{4,10})\b',
]

# Приоритетные паттерны для ИТОГОВОЙ суммы (TOTAL)
AMOUNT_PATTERNS_TOTAL = [
    r'\bTOTAL\s*DUE\b[:\s]*\$?\s*([\d,]+(?:\.\d{1,2})?)',
    r'\bGrand\s*Total\b[:\s]*\$?\s*([\d,]+(?:\.\d{1,2})?)',
    r'\bTOTAL\b[:\s]*\$?\s*([\d,]+(?:\.\d{1,2})?)',
    r'\bИТОГО\b[:\s]*\$?\s*([\d,]+(?:\.\d{1,2})?)',
    r'\bAmount\s+Due\b[:\s]*\$?\s*([\d,]+(?:\.\d{1,2})?)',
]

# Паттерны для промежуточной суммы (Subtotal) — используются только если TOTAL не найден
AMOUNT_PATTERNS_SUBTOTAL = [
    r'\bSubtotal\b[:\s]*\$?\s*([\d,]+(?:\.\d{1,2})?)',
    r'\bСУММА\b[:\s]*\$?\s*([\d,]+(?:\.\d{1,2})?)',
]

# Прочие fallback‑паттерны (если совсем ничего не нашлось)
AMOUNT_PATTERNS_FALLBACK = [
    r'(?:Total|Amount|Due|Итого|Сумма)[:\s]*\$?\s*([\d,]+(?:\.\d{1,2})?)',
    r'\$\s*([\d,]+(?:\.\d{1,2})?)',
    r'([\d,]+(?:\.\d{1,2})?)\s*(?:USD|EUR|RUB|GBP|руб\.?|₽)',
]

DATE_PATTERNS = [
    r'\b(\d{4}[-/]\d{2}[-/]\d{2})\b',
    r'\b(\d{2}[-/]\d{2}[-/]\d{4})\b',
    r'\b(\d{1,2}\s+(?:January|February|March|April|May|June|July|August|'
    r'September|October|November|December|Jan|Feb|Mar|Apr|Jun|Jul|Aug|Sep|Oct|Nov|Dec)'
    r'\s+\d{4})\b',
    r'\b((?:January|February|March|April|May|June|July|August|'
    r'September|October|November|December)\s+\d{1,2},?\s+\d{4})\b',
    r'\b(\d{2}\.\d{2}\.\d{4})\b',
]

EMAIL_PATTERN = r'\b([A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,})\b'
CURRENCY_MAP  = {"$": "USD", "€": "EUR", "£": "GBP", "₽": "RUB"}


def _first_match(patterns: list, text: str):
    for pattern in patterns:
        m = re.search(pattern, text, re.IGNORECASE)
        if m:
            return m.group(1).strip()
    return None


def _clean_invoice_number(raw: str) -> str:
    """Исправляет типичные OCR‑артефакты в номере документа."""
    if not raw:
        return raw
    # Замена 'L' на '1' в конце строки или если L идёт после цифр/дефиса
    raw = re.sub(r'(?<=[\d\-])L\b', '1', raw)
    # Замена 'O' (буква) на '0' в цифровых контекстах
    raw = re.sub(r'(?<=[\d\-])O(?=\d|$)', '0', raw)
    return raw


def _extract_amount(text: str):
    # 1. Ищем валюту по символу или коду
    currency_hint = None
    for sym, code in CURRENCY_MAP.items():
        if sym in text:
            currency_hint = code
            break
    if not currency_hint:
        for code in ["USD", "EUR", "RUB", "GBP"]:
            if code in text.upper():
                currency_hint = code
                break

    # 2. Приоритет: сначала TOTAL, потом SUBTOTAL, потом fallback
    raw = _first_match(AMOUNT_PATTERNS_TOTAL, text)
    if raw is None:
        raw = _first_match(AMOUNT_PATTERNS_SUBTOTAL, text)
    if raw is None:
        raw = _first_match(AMOUNT_PATTERNS_FALLBACK, text)

    if raw:
        raw = raw.replace(",", "")
        return f"{raw} {currency_hint}" if currency_hint else raw
    return None


def _extract_vendor_spacy(text: str):
    if nlp is None:
        return None
    doc  = nlp(text[:2000])
    orgs = [ent.text.strip() for ent in doc.ents if ent.label_ == "ORG"]
    return orgs[0] if orgs else None


def _extract_vendor_regex(text: str):
    patterns = [
        r'(?:From|Vendor|Supplier|Company|Поставщик|От кого)[:\s]+([A-ZА-ЯЁ][A-Za-zА-Яа-яЁё\s&.,\-]{2,50})',
        r'(?:Seller|Продавец|Исполнитель)[:\s]+([A-ZА-ЯЁ][A-Za-zА-Яа-яЁё\s&.,\-]{2,50})',
    ]
    return _first_match(patterns, text)


# ═══════════════════════════════════════════════════════════════════════════════
# 4. ПУБЛИЧНЫЙ API
# ═══════════════════════════════════════════════════════════════════════════════

def parse_invoice_data(text: str) -> dict:
    if not text or not text.strip():
        return {}

    raw_inv_num = _first_match(INVOICE_NUMBER_PATTERNS, text)
    invoice_number = _clean_invoice_number(raw_inv_num) if raw_inv_num else None

    return {
        "invoice_number": invoice_number,
        "amount":         _extract_amount(text),
        "date":           _first_match(DATE_PATTERNS, text),
        "vendor":         _extract_vendor_spacy(text) or _extract_vendor_regex(text),
        "email":          (lambda m: m.group(1) if m else None)(re.search(EMAIL_PATTERN, text)),
    }


def extract_from_pdf(pdf_bytes: bytes) -> tuple:
    text = extract_text_from_pdf(pdf_bytes)
    if not text.strip():
        raise ValueError("PDF не содержит извлекаемого текста")
    return parse_invoice_data(text), text


def extract_from_image(image_bytes: bytes) -> tuple:
    text = extract_text_from_image(image_bytes)
    if not text.strip():
        raise ValueError("OCR не нашёл текст на изображении")
    return parse_invoice_data(text), text