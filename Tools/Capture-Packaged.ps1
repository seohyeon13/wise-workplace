# Capture the actual Win64 build after the first 95 rendered frames.
param(
    [Parameter(Mandatory=$true)][ValidatePattern('^[0-9]{8}-[0-9]{6}$')][string]$Build,
    [Parameter(Mandatory=$true)][ValidatePattern('^[a-zA-Z][a-zA-Z0-9_]*$')][string]$Label,
    [switch]$CompareTAA,
    [switch]$CompareHistory
)
$ErrorActionPreference='Stop'
$root=Split-Path -Parent $PSScriptRoot
& (Join-Path $PSScriptRoot 'Set-ProjectTemp.ps1')
$launcher=Join-Path $root "Builds\$Build\Windows\Play-SafeFactory.cmd"
$image=Join-Path $root "Review\$Label.png"
if(Test-Path -LiteralPath $image){throw "Image exists $image"}
$dest=$image.Replace('\','/')
$mode=if($CompareTAA){'r.AntiAliasingMethod 2,'}else{''}
if($CompareHistory){$mode='r.TSR.History.ScreenPercentage 100,'}
$commands='t.MaxFPS 60,DisableAllScreenMessages,'+$mode+('DEFER '*95)+"Shot filename=$dest -nosuffix"
& $launcher -unattended -windowed -ResX=1280 -ResY=720 -NoSplash -seconds=24 "-UserDir=$root\Saved\GameStores" "-abslog=$root\Saved\Logs\$Label.log" "-ExecCmds=$commands"
if($LASTEXITCODE -ne 0){throw "Game exit $LASTEXITCODE"}
if(!(Test-Path -LiteralPath $image)){throw "No image $image"}
Get-Item -LiteralPath $image | Select-Object Name,Length

