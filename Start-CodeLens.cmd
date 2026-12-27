@echo off
cd /d "%~dp0"
python -I -c "import sys;assert sys.version_info>=(3,12)"
if errorlevel 1 goto fail
python -E -s live.py demo --open
if not errorlevel 1 exit /b
:fail
echo Check Python 3.12 or newer and the error above.
pause
