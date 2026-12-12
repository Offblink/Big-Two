@echo off
REM 打包成单文件 exe（需要 pyinstaller）
cd /d "%~dp0.."
pyinstaller --noconfirm --onefile --windowed --icon icon.ico main.py
