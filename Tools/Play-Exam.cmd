@echo off
setlocal
set "SAFEFACTORY_START=Exam"
call "%~dp0Play-SafeFactory.cmd" %*
exit /b %errorlevel%
