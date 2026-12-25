@echo off
setlocal
cd /d "%~dp0"
set "PATH=C:\Program Files (x86)\Embarcadero\Studio\37.0\bin;%PATH%"
python build.py
exit /b %errorlevel%
