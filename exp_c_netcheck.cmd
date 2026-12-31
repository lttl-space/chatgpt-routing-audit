@echo off
cd /d "%~dp0"
.venv\Scripts\python.exe -X utf8 exp_c_netcheck.py
pause
