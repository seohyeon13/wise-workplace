# Exercise the same launcher as players, without a console or external keyboard driver.
param([Parameter(Mandatory=$true)][ValidatePattern('^[0-9]{8}-[0-9]{6}$')][string]$Build)
$ErrorActionPreference='Stop'
$root=Split-Path -Parent $PSScriptRoot
$launcher=Join-Path $root "Builds\$Build\Windows\Play-SafeFactory.cmd"
$log=Join-Path $root "Saved\Logs\Operator-$Build.log"
$dest=Join-Path $root "Review\Operator-$Build"
& (Join-Path $PSScriptRoot 'Set-ProjectTemp.ps1')
New-Item -Path $dest -ItemType Directory -ErrorAction Stop | Out-Null
$queue=@('t.MaxFPS 30','DisableAllScreenMessages')
function Get-DeferredCommand([int]$Frame,[string]$Instruction) { ('DEFER '*$Frame)+$Instruction }
function Get-ViewCommand([int]$Frame,[string]$Label) {
    $path=(Join-Path $dest "$Label.png").Replace('\','/')
    Get-DeferredCommand $Frame "Shot filename=$path -nosuffix"
}
$queue+=Get-ViewCommand 24 'third'
$queue+=Get-DeferredCommand 26 'Input.+key V'
$queue+=Get-DeferredCommand 27 'Input.-key V'
$queue+=Get-DeferredCommand 31 'Input.+key K'
$queue+=Get-DeferredCommand 32 'Input.-key K'
$queue+=Get-ViewCommand 42 'first'
$queue+=Get-DeferredCommand 44 'Input.+key V'
$queue+=Get-DeferredCommand 45 'Input.-key V'
$queue+=Get-DeferredCommand 52 'Input.+key C'
$queue+=Get-DeferredCommand 53 'Input.-key C'
$queue+=Get-ViewCommand 64 'crouch'
$queue+=Get-DeferredCommand 66 'Input.+key LeftShift'
$queue+=Get-DeferredCommand 67 'Input.-key LeftShift'
$queue+=Get-DeferredCommand 77 'Input.+key D'
$queue+=Get-ViewCommand 92 'walk'
$queue+=Get-DeferredCommand 96 'Input.-key D'
$queue+=Get-ViewCommand 111 'standing'
$exec='-ExecCmds='+($queue -join ',')
if ($exec.Length -gt 6950) {throw 'Too many frame commands for the Windows launcher'}
& $launcher -unattended -windowed -ResX=1280 -ResY=720 -d3d11 -NoSplash -seconds=22 "-UserDir=$root\Saved\GameOperator" "-abslog=$log" "$exec"
if ($LASTEXITCODE -ne 0) {throw "Game exit $LASTEXITCODE"}
$report=Get-Content -LiteralPath $log -Raw
foreach ($token in 'OP_READY','OP_FIRST','OP_THIRD','OP_OUTFIT','S01_READY','S01_CONNECTED5','S01_CONNECTED6','LogExit: Exiting.') {
    if (!$report.Contains($token)){throw "Missing $token"}
}
if ($report -match 'Fatal error:|Blueprint Runtime Error|Accessed None|: Error:'){throw "See $log"}
foreach ($key in 'first','third','crouch','walk','standing'){
    Get-Item -LiteralPath "$dest\$key.png" | Select-Object FullName,Length
}

# A second launch keeps the command line short. Hold the gesture and camera
# keys for several frames to detect repeated actions from a single press.
$actionLog=Join-Path $root "Saved\Logs\Operator-$Build-Actions.log"
$queue=@('t.MaxFPS 30','t.OverrideFPS 30','DisableAllScreenMessages')
$queue+=Get-DeferredCommand 8 'Input.+key F'
$queue+=Get-DeferredCommand 10 'Input.-key F'
$queue+=Get-ViewCommand 29 'wave'
$queue+=Get-DeferredCommand 39 'Input.+key SpaceBar'
$queue+=Get-DeferredCommand 41 'Input.-key SpaceBar'
$queue+=Get-ViewCommand 52 'jump'
$queue+=Get-DeferredCommand 67 'Input.+key V'
$queue+=Get-DeferredCommand 69 'Input.-key V'
$queue+=Get-DeferredCommand 75 'Input.+key Q'
$queue+=Get-DeferredCommand 78 'Input.-key Q'
$queue+=Get-ViewCommand 94 'point'
$queue+=Get-DeferredCommand 116 'Input.+key V'
$queue+=Get-DeferredCommand 118 'Input.-key V'
$queue+=Get-ViewCommand 132 'return'
$exec='-ExecCmds='+($queue -join ',')
if ($exec.Length -gt 6950) {throw 'Too many actions for the Windows launcher'}
& $launcher -unattended -windowed -ResX=1280 -ResY=720 -d3d11 -NoSplash -NoSound -seconds=9 "-UserDir=$root\Saved\GameOperator" "-abslog=$actionLog" "$exec"
if ($LASTEXITCODE -ne 0) {throw "Action test exit $LASTEXITCODE"}
$report=Get-Content -LiteralPath $actionLog -Raw
foreach ($token in 'OP_WAVE','OP_POINT','OP_FIRST','OP_THIRD','LogExit: Exiting.') {
    if ([regex]::Matches($report,[regex]::Escape($token)).Count -ne 1) {throw "Unexpected count for $token"}
}
if ($report -match 'Fatal error:|Blueprint Runtime Error|Accessed None|: Error:'){throw "See $actionLog"}
foreach ($key in 'wave','jump','point','return'){
    Get-Item -LiteralPath "$dest\$key.png" | Select-Object FullName,Length
}
