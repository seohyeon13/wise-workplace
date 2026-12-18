@echo off
setlocal
set "SAFEFACTORY_START=Shipyard"
call "%~dp0Play-SafeFactory.cmd" %*
exit /b %errorlevel%
