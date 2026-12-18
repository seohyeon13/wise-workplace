@echo off
setlocal
set "SAFEFACTORY_START=Original"
call "%~dp0Play-SafeFactory.cmd" %*
exit /b %errorlevel%
