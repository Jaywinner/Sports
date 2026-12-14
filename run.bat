@echo off
REM Launch the OFF THE RECORD studio.
cd /d "%~dp0"
python -m pip install -q -r requirements.txt
python main.py dashboard
