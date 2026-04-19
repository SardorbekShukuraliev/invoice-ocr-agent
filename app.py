"""
app.py — Главное Streamlit-приложение
Полностью локальное: без внешних API, база данных SQLite
"""

import json
import io
import streamlit as st
import pandas as pd
from PIL import Image

from database import init_db, save_invoice, get_all_invoices, delete_invoice
from extractor import extract_from_pdf, extract_from_image

# ─── Инициализация ────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Invoice OCR Agent",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="expanded",
)
init_db()

# ─── Стили ────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
    .block-container { padding-top: 1.5rem; }
    h1 { color: #1e3a5f; }
    .stMetric { background: #f8fafc; border-radius: 8px; padding: 0.5rem; }
    .badge-ok  { background:#d1fae5; color:#065f46; padding:3px 10px;
                 border-radius:12px; font-size:0.85rem; font-weight:600; }
    .badge-err { background:#fee2e2; color:#991b1b; padding:3px 10px;
                 border-radius:12px; font-size:0.85rem; font-weight:600; }
    div[data-testid="stExpander"] { border:1px solid #e2e8f0; border-radius:8px; }
</style>
""", unsafe_allow_html=True)

# ─── Заголовок ────────────────────────────────────────────────────────────────
st.title("📄 Intelligent Invoice & Receipt OCR Agent")
st.caption("Локальная обработка документов: OpenCV · pytesseract · spaCy · Regex · SQLite")

# ─── Боковая панель ──────────────────────────────────────────────────────────
with st.sidebar:
    st.header("ℹ️ О проекте")
    st.markdown("""
**Стек технологий:**
- 🖼️ OpenCV — предобработка изображений
- 🔤 pytesseract — OCR (извлечение текста)
- 📑 PyPDF2 — чтение PDF
- 🧠 spaCy NER — распознавание сущностей
- 🔍 Regex — поиск паттернов
- 🗄️ SQLite + SQLAlchemy — локальная БД
    """)
    st.divider()
    st.markdown("**Поддерживаемые форматы:**")
    st.markdown("📑 PDF  |  🖼️ PNG, JPG, JPEG, TIFF, BMP, WEBP")
    st.divider()
    st.markdown("**База данных:**")
    invoices = get_all_invoices()
    st.metric("Записей в БД", len(invoices))

# ─── Вкладки ─────────────────────────────────────────────────────────────────
tab_upload, tab_history = st.tabs(["📤 Загрузка и обработка", "📚 История счетов"])

# ═══════════════════════════════════════════════════════════════════════════════
# TAB 1 — Загрузка и обработка
# ═══════════════════════════════════════════════════════════════════════════════
with tab_upload:

    uploaded_file = st.file_uploader(
        "Загрузите счёт, чек или накладную",
        type=["pdf", "png", "jpg", "jpeg", "tiff", "bmp", "webp"],
        label_visibility="visible",
    )

    if uploaded_file is None:
        st.info("👆 Загрузите PDF или изображение для начала работы")
        st.stop()

    # ── Две колонки: превью | результат ──────────────────────────────────────
    col_left, col_right = st.columns([1, 1], gap="large")

    with col_left:
        st.subheader("📎 Предпросмотр")
        is_pdf = uploaded_file.type == "application/pdf"

        if is_pdf:
            st.info(f"📑 **{uploaded_file.name}**\n\nРазмер: {uploaded_file.size / 1024:.1f} КБ")
        else:
            try:
                img = Image.open(uploaded_file)
                st.image(img, caption=uploaded_file.name, use_column_width=True)
                st.caption(f"Разрешение: {img.size[0]} × {img.size[1]} px  |  {uploaded_file.size/1024:.1f} КБ")
                uploaded_file.seek(0)
            except Exception as e:
                st.error(f"Не удалось отобразить изображение: {e}")
                uploaded_file.seek(0)

    with col_right:
        st.subheader("🔍 Результат извлечения")

        if st.button("🚀 Обработать документ", type="primary", use_container_width=True):
            raw_bytes = uploaded_file.read()
            with st.spinner("⚙️ OpenCV обрабатывает изображение..."):
                try:
                    if is_pdf:
                        data, raw_text = extract_from_pdf(raw_bytes)
                    else:
                        data, raw_text = extract_from_image(raw_bytes)

                    st.session_state["ocr_data"]     = data
                    st.session_state["ocr_raw_text"] = raw_text
                    st.session_state["ocr_filename"] = uploaded_file.name
                    st.session_state["ocr_done"]     = True

                except ValueError as ve:
                    st.error(f"❌ {ve}")
                    st.session_state["ocr_done"] = False
                except Exception as e:
                    st.error(f"❌ Ошибка обработки: {e}")
                    st.session_state["ocr_done"] = False

        # ── Вывод результатов ─────────────────────────────────────────────
        if st.session_state.get("ocr_done"):
            data     = st.session_state["ocr_data"]
            raw_text = st.session_state["ocr_raw_text"]
            fname    = st.session_state["ocr_filename"]

            st.success("✅ Данные успешно извлечены!")

            # Карточки метрик
            st.markdown("#### 📊 Ключевые данные")
            c1, c2, c3 = st.columns(3)
            c1.metric("💰 Сумма",       data.get("amount")         or "—")
            c2.metric("📅 Дата",         data.get("date")           or "—")
            c3.metric("🔢 Номер счёта", data.get("invoice_number") or "—")

            st.markdown(f"**🏢 Поставщик:** {data.get('vendor') or '—'}")
            st.markdown(f"**📧 Email:** {data.get('email') or '—'}")

            # JSON
            with st.expander("📋 JSON (для разработчиков)", expanded=False):
                st.json(data)

            # Сырой текст OCR
            with st.expander("📝 Распознанный текст (OCR)", expanded=False):
                st.text_area("", value=raw_text, height=200, label_visibility="collapsed")

            st.divider()

            # Кнопки действий
            btn_save, btn_json = st.columns(2)

            with btn_save:
                if st.button("💾 Сохранить в базу данных", use_container_width=True):
                    ok = save_invoice(data, fname, raw_text)
                    if ok:
                        st.success("✅ Данные сохранены в SQLite базу данных!")
                        st.session_state["ocr_done"] = False
                        st.rerun()
                    else:
                        st.error("❌ Ошибка при сохранении в базу данных")

            with btn_json:
                json_str = json.dumps(data, ensure_ascii=False, indent=2)
                st.download_button(
                    label="⬇️ Скачать JSON",
                    data=json_str.encode("utf-8"),
                    file_name=f"invoice_{data.get('invoice_number', 'result')}.json",
                    mime="application/json",
                    use_container_width=True,
                )

# ═══════════════════════════════════════════════════════════════════════════════
# TAB 2 — История
# ═══════════════════════════════════════════════════════════════════════════════
with tab_history:
    st.subheader("📚 История обработанных счетов")

    col_r, col_exp, _ = st.columns([1, 1, 4])
    with col_r:
        if st.button("🔄 Обновить"):
            st.rerun()

    records = get_all_invoices()

    if not records:
        st.info("База данных пуста. Обработайте и сохраните хотя бы один документ.")
    else:
        rows = [r.to_dict() for r in records]
        df = pd.DataFrame(rows).rename(columns={
            "id":             "ID",
            "filename":       "Файл",
            "invoice_number": "Номер счёта",
            "amount":         "Сумма",
            "date":           "Дата",
            "vendor":         "Поставщик",
            "email":          "Email",
            "created_at":     "Добавлен",
        })

        st.dataframe(df.drop(columns=["ID"]), use_container_width=True, hide_index=True)
        st.caption(f"Итого записей: **{len(records)}**")

        # Экспорт CSV
        with col_exp:
            csv_data = df.to_csv(index=False, encoding="utf-8-sig")
            st.download_button(
                "⬇️ Экспорт CSV",
                data=csv_data.encode("utf-8-sig"),
                file_name="invoices.csv",
                mime="text/csv",
            )

        # Удаление записи
        st.divider()
        with st.expander("🗑️ Удалить запись"):
            del_id = st.number_input("ID записи для удаления", min_value=1, step=1)
            if st.button("Удалить", type="secondary"):
                if delete_invoice(int(del_id)):
                    st.success(f"Запись #{del_id} удалена")
                    st.rerun()
                else:
                    st.error(f"Запись #{del_id} не найдена")
