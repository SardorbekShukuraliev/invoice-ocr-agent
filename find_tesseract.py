"""
find_tesseract.py — Находит Tesseract на Windows и прописывает путь автоматически.
Запуск: python find_tesseract.py
"""
import os
import sys
import subprocess
from pathlib import Path

print("=" * 55)
print("  Поиск Tesseract OCR на вашем компьютере...")
print("=" * 55)

# Все возможные места установки Tesseract на Windows
SEARCH_PATHS = [
    r"C:\Program Files\Tesseract-OCR\tesseract.exe",
    r"C:\Program Files (x86)\Tesseract-OCR\tesseract.exe",
    r"C:\Users\{}\AppData\Local\Programs\Tesseract-OCR\tesseract.exe".format(os.environ.get("USERNAME", "")),
    r"C:\Tesseract-OCR\tesseract.exe",
    r"C:\tesseract\tesseract.exe",
    r"D:\Program Files\Tesseract-OCR\tesseract.exe",
    r"D:\Tesseract-OCR\tesseract.exe",
]

found_path = None

# 1. Проверяем стандартные пути
print("\n[1/3] Проверяю стандартные пути...")
for p in SEARCH_PATHS:
    if Path(p).exists():
        found_path = p
        print(f"  ✅ Найден: {p}")
        break

# 2. Ищем через where (если в PATH)
if not found_path:
    print("\n[2/3] Ищу через системную команду where...")
    try:
        result = subprocess.run(["where", "tesseract"], capture_output=True, text=True)
        if result.returncode == 0:
            found_path = result.stdout.strip().split("\n")[0]
            print(f"  ✅ Найден через where: {found_path}")
    except Exception:
        pass

# 3. Рекурсивный поиск по дискам
if not found_path:
    print("\n[3/3] Рекурсивный поиск по дискам C: и D:...")
    for drive in ["C:\\", "D:\\"]:
        if not Path(drive).exists():
            continue
        for root, dirs, files in os.walk(drive):
            # Не заходим в системные папки
            dirs[:] = [d for d in dirs if d not in [
                "Windows", "System32", "SysWOW64", "$Recycle.Bin",
                "ProgramData", "AppData", "node_modules"
            ]]
            if "tesseract.exe" in files:
                found_path = os.path.join(root, "tesseract.exe")
                print(f"  ✅ Найден: {found_path}")
                break
        if found_path:
            break

# ── Результат ────────────────────────────────────────────────────────────────
print("\n" + "=" * 55)

if found_path:
    tess_dir = str(Path(found_path).parent)
    print(f"  📍 Tesseract найден: {found_path}")
    print(f"  📁 Папка: {tess_dir}")

    # Проверяем версию
    try:
        ver = subprocess.run([found_path, "--version"], capture_output=True, text=True)
        ver_line = ver.stderr.split("\n")[0] if ver.stderr else ver.stdout.split("\n")[0]
        print(f"  🔢 Версия: {ver_line}")
    except Exception:
        pass

    # Записываем путь в файл .tesseract_path
    with open(".tesseract_path", "w") as f:
        f.write(found_path)
    print(f"\n  ✅ Путь сохранён в файл .tesseract_path")
    print(f"\n  Перезапусти приложение: streamlit run app.py")

else:
    print("  ❌ Tesseract не найден на компьютере!")
    print()
    print("  Скачай и установи:")
    print("  https://github.com/UB-Mannheim/tesseract/wiki")
    print("  Файл: tesseract-ocr-w64-setup-5.x.x.exe")
    print()
    print("  При установке выбери языки: English + Russian")

print("=" * 55)
