# 📄 Intelligent Invoice & Receipt OCR Agent

Полностью локальное веб-приложение на Streamlit для автоматического извлечения данных из счетов и чеков.

**Технологии:** OpenCV · pytesseract · PyPDF2 · spaCy NER · Regex · SQLite · SQLAlchemy

---

## 📁 Структура проекта

```
invoice_ocr_app/
├── app.py            ← Главное Streamlit-приложение
├── extractor.py      ← OCR + NLP + Regex (извлечение данных)
├── database.py       ← SQLite база данных (SQLAlchemy ORM)
├── requirements.txt  ← Python-зависимости
├── install.bat       ← Установка для Windows (двойной клик)
├── run.bat           ← Запуск для Windows (двойной клик)
├── install.sh        ← Установка для macOS/Linux
├── run.sh            ← Запуск для macOS/Linux
└── README.md         ← Эта инструкция
```

---

## 🖥️ Установка на Windows

### Шаг 1 — Установите Python 3.10

1. Перейдите на https://www.python.org/downloads/release/python-3100/
2. Скачайте `Windows installer (64-bit)`
3. При установке **обязательно** поставьте галочку **"Add Python to PATH"**
4. Нажмите "Install Now"

Проверка в командной строке:
```
python --version
```
Должно вывести: `Python 3.10.x`

---

### Шаг 2 — Установите Tesseract OCR

> Tesseract нужен только для обработки изображений (PNG, JPG).
> Для PDF-файлов он **не требуется**.

1. Скачайте установщик:
   👉 https://github.com/UB-Mannheim/tesseract/wiki
   Файл: `tesseract-ocr-w64-setup-5.x.x.exe`

2. Запустите установщик.

3. В процессе установки выберите дополнительные языки:
   - ✅ **Russian** (для русских документов)
   - ✅ **English** (выбран по умолчанию)

4. Запомните путь установки (обычно `C:\Program Files\Tesseract-OCR`)

5. Добавьте Tesseract в PATH:
   - Нажмите Win + R → введите `sysdm.cpl` → Enter
   - Вкладка "Дополнительно" → "Переменные среды"
   - В разделе "Системные переменные" найдите `Path` → "Изменить"
   - Нажмите "Создать" и введите: `C:\Program Files\Tesseract-OCR`
   - Нажмите OK во всех окнах

6. Проверка (откройте новую CMD):
   ```
   tesseract --version
   ```

---

### Шаг 3 — Установите зависимости проекта

1. Откройте папку проекта в Проводнике
2. Дважды кликните на **`install.bat`**
3. Дождитесь завершения (скачает все пакеты и spaCy модель)

Или вручную в CMD (из папки проекта):
```cmd
pip install -r requirements.txt
python -m spacy download en_core_web_sm
```

---

### Шаг 4 — Запустите приложение

Дважды кликните на **`run.bat`**

Или в CMD:
```cmd
streamlit run app.py
```

Браузер откроется автоматически: **http://localhost:8501**

---

## 🐧 Установка на Ubuntu / Debian Linux

```bash
# 1. Системные зависимости
sudo apt update
sudo apt install -y python3.10 python3-pip tesseract-ocr tesseract-ocr-rus tesseract-ocr-eng

# 2. Python-пакеты
pip3 install -r requirements.txt

# 3. spaCy модель
python3 -m spacy download en_core_web_sm

# 4. Запуск
streamlit run app.py
```

---

## 🍎 Установка на macOS

```bash
# 1. Tesseract через Homebrew
brew install tesseract tesseract-lang

# 2. Python-пакеты
pip3 install -r requirements.txt

# 3. spaCy модель
python3 -m spacy download en_core_web_sm

# 4. Запуск
streamlit run app.py
```

---

## ✅ Проверка установки

Запустите в CMD/терминале из папки проекта:
```
python check_install.py
```

---

## 🔧 Возможные ошибки

| Ошибка | Решение |
|--------|---------|
| `tesseract is not installed or not in PATH` | Добавьте Tesseract в PATH (Шаг 2) и перезапустите CMD |
| `No module named 'cv2'` | Выполните: `pip install opencv-python` |
| `OSError: [E050] Can't find model 'en_core_web_sm'` | Выполните: `python -m spacy download en_core_web_sm` |
| `ModuleNotFoundError: No module named 'streamlit'` | Выполните: `pip install -r requirements.txt` |
| Пустой JSON после обработки | Документ плохого качества — улучшите сканирование или используйте PDF |

---

## 🗄️ База данных

- Файл базы данных: `invoices.db` (создаётся автоматически в папке проекта)
- Просмотр через браузер: скачайте **DB Browser for SQLite** → https://sqlitebrowser.org
- Экспорт: кнопка "⬇️ Экспорт CSV" во вкладке "История счетов"

---

## 📊 Как работает извлечение данных

```
Файл загружен
    │
    ├── PDF → PyPDF2 → текст
    │
    └── Изображение → OpenCV (предобработка) → pytesseract (OCR) → текст
                         │
                         ├── Grayscale + деnoising
                         ├── Adaptive threshold
                         └── Morphological cleanup
                                      │
                              Текст передаётся в NLP-модуль
                                      │
                         ┌────────────┴────────────┐
                     Regex паттерны           spaCy NER
                  (номера, суммы, даты,     (организации,
                   email-адреса)             поставщики)
                         └────────────┬────────────┘
                                      │
                                 JSON результат
                                      │
                              SQLite (invoices.db)
```

---

## 📝 Пример результата

```json
{
  "invoice_number": "INV-2026-001",
  "amount": "1200 USD",
  "date": "2026-04-12",
  "vendor": "ABC Supplies",
  "email": "info@abc.com"
}
```
