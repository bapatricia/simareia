@echo off
rem Abre o SimAreia no navegador. Feche esta janela para encerrar o app.
cd /d "%~dp0"
"%LOCALAPPDATA%\Programs\Python\Python312\python.exe" -m streamlit run app.py
pause
