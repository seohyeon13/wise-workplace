# Exercise the shipping map in our Windows Development build with a clean game directory.
# The camera moves are console commands for this test session only.
param([Parameter(Mandatory=$true)][ValidatePattern('^[0-9]{8}-[0-9]{6}$')][string]$Build)
$ErrorActionPreference='Stop'
$root=Split-Path -Parent $PSScriptRoot
$launcher=Join-Path $root "Builds\$Build\Windows\Play-SafeFactory.cmd"
$log=Join-Path $root "Saved\Logs\Operator-$Build-Crew.log"
$dest=Join-Path $root "Review\Operator-$Build\Crew"
& (Join-Path $PSScriptRoot 'Set-ProjectTemp.ps1')
New-Item -Path $dest -ItemType Directory -Force | Out-Null
$queue=@('t.MaxFPS 30','t.OverrideFPS 30','DisableAllScreenMessages')
function New-FrameCommand([int]$Frame,[string]$Instruction) { ('DEFER '*$Frame)+$Instruction }
function New-CrewShot([int]$Frame,[string]$Name) {
    $path=(Join-Path $dest "$Name.png").Replace('\','/')
    New-FrameCommand $Frame "Shot filename=$path -nosuffix"
}
$queue+=New-FrameCommand 8 'Input.+key H'
$queue+=New-FrameCommand 9 'Input.-key H'
$queue+=New-FrameCommand 12 'Input.+key V'
$queue+=New-FrameCommand 14 'Input.-key V'
$queue+=New-FrameCommand 29 'FOV 63'
$queue+=New-FrameCommand 31 'BugItGo -305 692 92 -12 150 0'
$queue+=New-CrewShot 47 'station'
$queue+=New-FrameCommand 50 'BugItGo -573 -418 92 -12 56 0'
$queue+=New-CrewShot 71 'tablet'
$queue+=New-FrameCommand 74 'BugItGo -307 625 92 -11 142 0'
$queue+=New-CrewShot 93 'aisle'
$queue+=New-FrameCommand 96 'BugItGo -327 29 92 -14 129 0'
$queue+=New-CrewShot 119 'pickup'
$queue+=New-FrameCommand 121 'BugItGo 763 378 92 -14 109 0'
$queue+=New-CrewShot 145 'bench'
$exec='-ExecCmds='+($queue -join ',')
if ($exec.Length -gt 6950) {throw 'Too many actions for the Windows launcher'}
& $launcher -unattended -windowed -ResX=1280 -ResY=720 -d3d11 -NoSplash -NoSound -seconds=14 "-UserDir=$root\Saved\GameCrew" "-abslog=$log" "$exec"
if ($LASTEXITCODE -ne 0) {throw "Crew test exit $LASTEXITCODE"}
$report=Get-Content -LiteralPath $log -Raw
foreach ($token in 'OP_READY','OP_FIRST','S01_READY','LogExit: Exiting.') {
    if (!$report.Contains($token)){throw "Missing $token"}
}
if ($report -match 'Fatal error:|Blueprint Runtime Error|Accessed None|: Error:|Command not recognized: BugItGo'){throw "See $log"}
foreach ($label in 'station','tablet','aisle','pickup','bench'){
    Get-Item -LiteralPath "$dest\$label.png" | Select-Object FullName,Length
}
