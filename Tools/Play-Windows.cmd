@echo off
setlocal
cd /d "%~dp0" || exit /b 1
set "TEMP=%CD%\SafeFactoryUE\Saved\Temp"
if not exist "%TEMP%\" mkdir "%TEMP%"
if not exist "%TEMP%\" exit /b 1
set "TMP=%TEMP%"
set "TMPDIR=%TEMP%"
set "SQLITE_TMPDIR=%TEMP%"
if not exist "SafeFactoryUE.exe" (
  echo The packaged SafeFactoryUE Windows folder is incomplete.
  pause
  exit /b 1
)
set "OPTIONS=-NoAnalytics -NoSteam -NoEOS -ini:Engine:[HTTP]:bEnableHttp=False,[SystemSettings]:r.PSOPrecache.GlobalShaders=0,[SystemSettings]:r.PSOPrecaching=0,[SystemSettings]:r.AntiAliasingMethod=2,[SystemSettings]:r.TemporalAA.Quality=2,[SystemSettings]:r.Tonemapper.Sharpen=0.38"
set "MODE=-FieldMenu"
if /i "%SAFEFACTORY_START%"=="Campus" set "MODE=-Field"
if /i "%SAFEFACTORY_START%"=="Shipyard" set "MODE=-Shipyard"
if /i "%SAFEFACTORY_START%"=="Exam" set "MODE=-Exam"
if /i "%SAFEFACTORY_START%"=="Original" set "MODE="
set "OPTIONS=%OPTIONS% %MODE%"
if /i "%~1"=="-unattended" goto verify
start "" ".\SafeFactoryUE.exe" %OPTIONS% -d3d11 -FieldScenery -ExecCmds="t.MaxFPS 40"
exit /b %errorlevel%
:verify
start "" /wait ".\SafeFactoryUE.exe" %OPTIONS% %*
exit /b %errorlevel%
