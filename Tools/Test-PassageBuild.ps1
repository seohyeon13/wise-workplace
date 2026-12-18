# Run the same north crossing as the last reel chapter, in the cooked map.
param([Parameter(Mandatory=$true)][ValidatePattern('^[0-9]{8}-[0-9]{6}$')][string]$Build)
$ErrorActionPreference='Stop'
$root=Split-Path -Parent $PSScriptRoot
$launcher=Join-Path $root "Builds\$Build\Windows\Play-SafeFactory.cmd"
$log=Join-Path $root "Saved\Logs\Operator-$Build-Passage.log"
$dest=Join-Path $root "Review\Operator-$Build\Passing"
& (Join-Path $PSScriptRoot 'Set-ProjectTemp.ps1')
New-Item -Path $dest -ItemType Directory -Force | Out-Null
$queue=@('t.MaxFPS 30','t.OverrideFPS 4','DisableAllScreenMessages')
function New-PassageCommand([int]$Frame,[string]$Instruction) { ('DEFER '*$Frame)+$Instruction }
function New-PassageShot([int]$Frame,[string]$Name) {
    $path=(Join-Path $dest "$Name.png").Replace('\','/')
    New-PassageCommand $Frame "Shot filename=$path -nosuffix"
}
# Use a longer simulation step to advance the quiet part of the work cycle.
# Return to 17 Hz before the carrier reaches the corner.
$queue+=New-PassageCommand 12 'BugItGo 71 1000 92 -36 -90 0'
$queue+=New-PassageCommand 32 'ShowHUD'
$queue+=New-PassageCommand 133 't.OverrideFPS 17'
$queue+=New-PassageShot 179 'approach'
$queue+=New-PassageShot 203 'beside'
$queue+=New-PassageCommand 203 'getall BP_FloorOperator_C LaneYRunner'
$queue+=New-PassageShot 228 'depart'
$exec='-ExecCmds='+($queue -join ',')
if ($exec.Length -gt 6950) {throw 'Too many actions for the Windows launcher'}
$started=Get-Date
& $launcher -unattended -windowed -ResX=1280 -ResY=720 -d3d11 -NoSplash -NoSound -seconds=45 "-UserDir=$root\Saved\GamePassage" "-abslog=$log" "$exec"
if ($LASTEXITCODE -ne 0) {throw "Passage test exit $LASTEXITCODE"}
$report=Get-Content -LiteralPath $log -Raw
foreach ($token in 'OP_READY','S01_READY','LogExit: Exiting.') {
    if (!$report.Contains($token)){throw "Missing $token"}
}
if ($report -match 'Fatal error:|Blueprint Runtime Error|Accessed None|: Error:|Command not recognized: (BugItGo|getall|ShowHUD)'){throw "See $log"}
$offset=[regex]::Match($report,'\.LaneYRunner\s*=\s*([0-9.]+)')
if (!$offset.Success -or [double]$offset.Groups[1].Value -lt 60.){throw "No sidestep detected in $log"}
foreach ($label in 'approach','beside','depart'){
    $file=Get-Item -LiteralPath "$dest\$label.png"
    if ($file.LastWriteTime -lt $started -or $file.Length -lt 30000){throw "Invalid capture $label"}
    $file | Select-Object FullName,Length
}
