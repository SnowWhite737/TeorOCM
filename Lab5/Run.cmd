@echo off
setlocal
cd /d "%~dp0"
set "PATH=C:\Program Files (x86)\Embarcadero\Studio\23.0\bin;%PATH%"
if not exist build\applications\ndSandbox.exe call Build.cmd
if not exist build\applications\ndSandbox.exe exit /b 1
cd build\applications
ndSandbox.exe
