@echo off
setlocal
cd /d "%~dp0" || exit /b 1
if exist "Web\game-build.txt" if not exist "Python\python.exe" (
   if not exist "Web\.venv\Scripts\python.exe" goto portable
   if not exist "Web\client\dist3d\index.html" if not exist "Web\client\dist\index.html" goto portable
   if not defined SF_WINDOWS_ROOT for /f "usebackq delims=" %%i in ("Web\game-build.txt") do if not exist "Builds\%%i\Windows\SafeFactoryUE\Binaries\Win64\SafeFactoryUE.exe" goto portable
)
set "TEMP=%CD%\Web\runtime\temp"
if exist "Web\game-build.txt" set "TEMP=%CD%\Saved\Tmp"
if not exist "%TEMP%\" mkdir "%TEMP%"
if not exist "%TEMP%\" exit /b 1
set "TMP=%TEMP%"
set "TMPDIR=%TEMP%"
set "SQLITE_TMPDIR=%TEMP%"
set "PYTHONUTF8=1"
set "PYTHONDONTWRITEBYTECODE=1"
set "PORT=8790"
if exist "Web\game-build.txt" set "PORT=8788"
if exist "Python\python.exe" (
   set "PY=%CD%\Python\python.exe"
) else if exist "Web\.venv\Scripts\python.exe" (
   set "PY=%CD%\Web\.venv\Scripts\python.exe"
) else (
   echo SafeFactory - the Python folder is missing. Please extract the entire ZIP.
   pause
   exit /b 1
)
if /i "%~1"=="--native" goto native
if /i "%~1"=="-unattended" goto verify
if defined SAFEFACTORY_START goto native
if not exist "Web\start.py" (
   echo SafeFactory - the Web folder is missing. Please extract the entire ZIP.
   pause
   exit /b 1
)
if exist "Web\client\dist3d\index.html" set "SF_WEB_ROOT=%CD%\Web\client\dist3d"
if exist "Web\game-build.txt" set "SF_DATA_HOME=%CD%\Web\runtime\main"
if not defined SF_DATA_HOME set "SF_DATA_HOME=%CD%\Web\runtime"
if /i "%~1"=="--check" (
   "%PY%" -X utf8 -B "Web\start.py" --game --port %PORT% --offline --validate
   exit /b
)
if /i "%~1"=="--no-browser" (
   "%PY%" -X utf8 -B "Web\start.py" --game --port %PORT% --no-browser
   exit /b
)
title SafeFactory ^| http://127.0.0.1:%PORT%
echo SafeFactory  -  http://127.0.0.1:%PORT%
echo Keep this window open while playing.
"%PY%" -X utf8 -B "Web\start.py" --game --port %PORT%
if errorlevel 1 (
   echo SafeFactory could not start. See README.md.
   pause
   exit /b 1
)
exit /b 0
:native
set "GAME=%CD%\Game"
if exist "Web\game-build.txt" for /f "usebackq delims=" %%i in ("Web\game-build.txt") do set "GAME=%CD%\Builds\%%i\Windows"
if exist "%GAME%\Play-SafeFactory.cmd" (
   call "%GAME%\Play-SafeFactory.cmd"
   exit /b
)
if not exist "%GAME%\SafeFactoryUE.exe" exit /b 1
cd /d "%GAME%" || exit /b 1
set "MODE=-FieldMenu"
if /i "%SAFEFACTORY_START%"=="Campus" set "MODE=-Field"
if /i "%SAFEFACTORY_START%"=="Shipyard" set "MODE=-Shipyard"
if /i "%SAFEFACTORY_START%"=="Exam" set "MODE=-Exam"
if /i "%SAFEFACTORY_START%"=="Original" set "MODE="
start "" ".\SafeFactoryUE.exe" -d3d11 -NoAnalytics -NoSteam -NoEOS %MODE% -ini:Engine:[HTTP]:bEnableHttp=False,[SystemSettings]:r.PSOPrecache.GlobalShaders=0,[SystemSettings]:r.PSOPrecaching=0,[SystemSettings]:r.AntiAliasingMethod=2,[SystemSettings]:r.TemporalAA.Quality=2,[SystemSettings]:r.Tonemapper.Sharpen=0.38 -FieldScenery -ExecCmds="t.MaxFPS 40"
exit /b %errorlevel%
:verify
set "GAME=%CD%\Game"
if exist "Web\game-build.txt" for /f "usebackq delims=" %%i in ("Web\game-build.txt") do set "GAME=%CD%\Builds\%%i\Windows"
if exist "%GAME%\Play-SafeFactory.cmd" (
   call "%GAME%\Play-SafeFactory.cmd" %*
   exit /b
)
cd /d "%GAME%" || exit /b 1
start "" /wait ".\SafeFactoryUE.exe" -FieldMenu -d3d11 -NoAnalytics -NoSteam -NoEOS -ini:Engine:[HTTP]:bEnableHttp=False %*
exit /b %errorlevel%
:portable
if not exist "SafeFactory\Play-SafeFactory.cmd" goto missing
for %%F in (
   "SafeFactory\Game\SafeFactoryUE\Binaries\Win64\SafeFactoryUE.exe"
   "SafeFactory\Game\SafeFactoryUE\Content\Paks\SafeFactoryUE-Windows.ucas"
   "SafeFactory\Game\SafeFactoryUE\Content\FieldData\Campus.sfmesh"
   "SafeFactory\Game\SafeFactoryUE\Content\FieldData\Main.sfmesh"
   "SafeFactory\Game\SafeFactoryUE\Content\FieldData\Port.sfmesh"
) do (
   if not exist %%F goto missing
   if %%~zF LSS 1024 goto missing
)
call ".\SafeFactory\Play-SafeFactory.cmd" %*
exit /b %errorlevel%
:missing
echo SafeFactory is incomplete. Use a Git clone with Git LFS installed.
echo From the repository root, run: git lfs pull --include="SafeFactory/**"
if "%~1"=="" pause
exit /b 1
