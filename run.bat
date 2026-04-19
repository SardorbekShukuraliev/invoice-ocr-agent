@echo off
chcp 65001 >nul
echo Запуск Invoice OCR Agent...
echo Открывается браузер: http://localhost:8501
echo Для остановки нажмите Ctrl+C
echo.
streamlit run app.py --server.port 8501
pause
