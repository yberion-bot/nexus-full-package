@echo off
REM Yberion OS Launcher - Desktop Shortcut Batch File
REM Creates a venv activation + GUI launch in one step

cd /d D:\nexus_full_package
call .venv\Scripts\activate.bat
python yberion_os_main.py %*
pause
