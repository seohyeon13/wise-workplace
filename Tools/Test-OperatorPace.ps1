# Time short live play without the simulation time override or screenshot stalls.
param([Parameter(Mandatory=$true)][ValidatePattern('^[0-9]{8}-[0-9]{6}$')][string]$Build,
      [switch]$RootLaunch)
$ErrorActionPreference='Stop'
$root=Split-Path -Parent $PSScriptRoot
$launcher=Join-Path $root "Builds\$Build\Windows\Play-SafeFactory.cmd"
$log=Join-Path $root "Saved\Logs\Operator-$Build-Pace.log"
if($RootLaunch) {
    $launcher=Join-Path $root 'Play-SafeFactory.cmd'
    if(!(Get-Content -LiteralPath $launcher -Raw).Contains("Builds\$Build\Windows\")){throw 'Root launcher does not match this build'}
    $log=Join-Path $root "Saved\Logs\Operator-$Build-Launcher.log"
}
& (Join-Path $PSScriptRoot 'Set-ProjectTemp.ps1')
$steps=@('t.MaxFPS 60')
function New-PaceCommand([int]$Frame,[string]$Instruction) { ('DEFER '*$Frame)+$Instruction }
$steps+=New-PaceCommand 65 'r.AntiAliasingMethod'
$steps+=New-PaceCommand 70 'Input.+key W'
$steps+=New-PaceCommand 85 'Input.+key F'
$steps+=New-PaceCommand 90 'Input.-key F'
$steps+=New-PaceCommand 147 'Input.-key W'
$steps+=New-PaceCommand 153 'Input.+key V'
$steps+=New-PaceCommand 160 'Input.-key V'
$steps+=New-PaceCommand 224 'r.ScreenPercentage'
$exec='-ExecCmds='+($steps -join ',')
if($exec.Length -gt 6950){throw 'Too many actions for the Windows launcher'}
& $launcher -unattended -windowed -ResX=1280 -ResY=720 -d3d11 -NoSplash -seconds=18 "-UserDir=$root\Saved\GameOperator" "-abslog=$log" "$exec"
if($LASTEXITCODE -ne 0){throw "Timing test exit $LASTEXITCODE"}
$report=Get-Content -LiteralPath $log -Raw
foreach($token in 'OP_READY','S01_READY','OP_WAVE','OP_FIRST','LogExit: Exiting.'){
    if(!$report.Contains($token)){throw "Missing $token"}
}
if ($report -match 'Fatal error:|Blueprint Runtime Error|Accessed None|: Error:'){throw "See $log"}
$timing=@(foreach($line in ($report -split "\r?\n")){
    if($line -match '^\[([0-9.:-]+)\]\[\s*(\d+)\](r\.AntiAliasingMethod = |r\.ScreenPercentage = |.*RequestExit\(0, FEngineLoop::Tick.Benchmarking\))'){
        $counter=[int]$Matches[2]
        $stamp=[datetime]::ParseExact($Matches[1],'yyyy.MM.dd-HH.mm.ss:fff',[cultureinfo]::InvariantCulture)
        [pscustomobject]@{stamp=$stamp;counter=$counter}
    }
})
if($timing.Count -lt 2 -or $timing[0].counter -lt 60){throw 'Missing time markers'}
$start=$timing[0]
$elapsed=($timing[-1].stamp-$start.stamp).TotalSeconds
$frames=0
foreach($i in 1..($timing.Count-1)) {
    $gap=($timing[$i].stamp-$timing[$i-1].stamp).TotalSeconds
    if($gap -gt 16.5){throw 'Gap too wide to read modulo 1000 frame stamps'}
    $frames+=($timing[$i].counter-$timing[$i-1].counter+1000)%1000
}
if($elapsed -le 2 -or $frames -lt 64 -or $frames/$elapsed -gt 61){throw 'Invalid elapsed time'}
$gpu=[regex]::Match($report,'LogRHI:\s+Name:\s+([^\r\n]+)').Groups[1].Value.Trim()
$summary=[ordered]@{
    build=$Build
    log=(Split-Path -Leaf $log)
    api='D3D11'
    adapter=$gpu
    window=@(1280,720)
    scope='Timed after 65 warm-up frames. Walk, wave, first person and idle in a single run. 60 fps cap, sound on. No capture or simulated clock.'
    frames=$frames
    elapsedSeconds=[math]::Round($elapsed,3)
    fps=[math]::Round($frames/$elapsed,1)
    markers=@(foreach($sample in $timing){[ordered]@{utc=$sample.stamp.ToString('o');frame=$sample.counter}})
}
$summary|ConvertTo-Json -Depth 4|Set-Content -LiteralPath "$root\Review\Operator-$Build\pace.json" -Encoding utf8
$summary|ConvertTo-Json -Depth 4

