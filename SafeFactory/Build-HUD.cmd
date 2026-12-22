@echo off
setlocal
cd /d "%~dp0" || exit /b 1
"%~dp0Python\python.exe" -X utf8 -B "%~dp0UnrealSource\Tools\build_hud.py" %*
set "RESULT=%ERRORLEVEL%"
if /i not "%~1"=="--no-pause" pause
exit /b %RESULT%
