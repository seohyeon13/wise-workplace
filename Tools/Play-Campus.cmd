@echo off
setlocal
set "SAFEFACTORY_START=Campus"
call "%~dp0Play-SafeFactory.cmd" %*
exit /b %errorlevel%
