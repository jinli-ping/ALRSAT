@echo off
:: ALRSAT 风险自评工具 — 一键启动
cd /d "%~dp0"
echo Starting ALRSAT...
start "" http://127.0.0.1:5000
python app.py
pause
