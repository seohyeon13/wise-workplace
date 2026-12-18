# Observe motion and printed screens in the cooked game using a fixed input camera.
param([Parameter(Mandatory=$true)][ValidatePattern('^[0-9]{8}-[0-9]{6}$')][string]$Build,
      [ValidateSet('All','Bench','Mill','Quality','Paint','Meter','Collector','Transfer','Recovery','Loading','Dispatch')][string]$Only='All')
$ErrorActionPreference='Stop'
$root=Split-Path -Parent $PSScriptRoot
$launcher=Join-Path $root "Builds\$Build\Windows\Play-SafeFactory.cmd"
$folder=Join-Path $root "Review\Operator-$Build\Cells"
& (Join-Path $PSScriptRoot 'Set-ProjectTemp.ps1')
New-Item -ItemType Directory -Path $folder -Force|Out-Null
function New-CellFrame([int]$Frame,[string]$Text) { ('DEFER '*$Frame)+$Text }
function Test-CellCamera([string]$Name,[int]$Rate,[string]$Camera,[int]$Field,[hashtable]$Shots,[int]$Seconds,[hashtable]$Moves=@{}) {
    if($Only -ne 'All' -and $Only -ne $Name){return}
    $log=Join-Path $root "Saved\Logs\Operator-$Build-$Name.log"
    $commands=@("t.MaxFPS 30","t.OverrideFPS $Rate",'DisableAllScreenMessages')
    $commands+=New-CellFrame 7 'Input.+key H'
    $commands+=New-CellFrame 8 'Input.-key H'
    $commands+=New-CellFrame 12 'Input.+key V'
    $commands+=New-CellFrame 14 'Input.-key V'
    # Set the lens and camera soon after changing view so that the cabinet
    # decals can stream in before the first close-up.
    $commands+=New-CellFrame 16 "FOV $Field"
    $commands+=New-CellFrame 17 "BugItGo $Camera"
    foreach($key in ($Moves.Keys|Sort-Object)){
        $commands+=New-CellFrame $key $Moves[$key]
    }
    foreach($key in ($Shots.Keys|Sort-Object)){
        $picture=(Join-Path $folder "$($Shots[$key]).png").Replace('\','/')
        $commands+=New-CellFrame $key "Shot filename=$picture -nosuffix"
    }
    $exec='-ExecCmds='+($commands -join ',')
    if ($exec.Length -gt 6870) {throw "Command too long for $Name"}
    $started=Get-Date
    & $launcher -unattended -windowed -ResX=1280 -ResY=720 -d3d11 -NoSplash -NoSound "-seconds=$Seconds" "-UserDir=$root\Saved\GameCells" "-abslog=$log" "$exec"
    if ($LASTEXITCODE -ne 0) {throw "Cell $Name exit $LASTEXITCODE"}
    $text=Get-Content -LiteralPath $log -Raw
    foreach ($token in 'OP_READY','OP_FIRST','S01_READY','S01_CONNECTEDQC','S01_PANEL_ONLINEQC','S01_PANEL_ONLINEBand','S01_PANEL_ONLINECount01','S01_PANEL_ONLINECount03','S01_PANEL_ONLINECount04','LogExit: Exiting.') {
        if (!$text.Contains($token)){throw "$log missing $token"}
    }
    if($text -match 'Fatal error:|Blueprint Runtime Error|Accessed None|: Error:|Failed to compile Material|Command not recognized: BugItGo|S01_PANEL_OFFLINE'){throw "See $log"}
    foreach($key in $Shots.Values){
        $picture=Get-Item -LiteralPath (Join-Path $folder "$key.png")
        if ($picture.LastWriteTime -lt $started -or $picture.Length -lt 30000){throw "Missing new frame $key"}
        $picture | Select-Object Name,Length
    }
}
Test-CellCamera 'Bench' 24 '683 464 92 -29 59 0' 45 @{112='drive1'; 146='raise'; 205='drive2'; 291='index'} 17
Test-CellCamera 'Mill' 30 '-331 -784 92 -10 -1 0' 81 @{42='roll1'; 110='roll2'; 143='roll3'} 9
Test-CellCamera 'Quality' 4 '612 948 92 -12 -16 0' 34 @{54='checklist'; 219='measure'; 237='accepted'; 282='record'} 76
# Keep the camera at eye level. Move in front of each casting for comparison.
Test-CellCamera 'Paint' 30 '-220 -748 92 -3 -159 0' 75 @{
    36='press01';49='press02';62='press03';75='press04';89='press05';103='press06'
} 9 @{
    38='BugItGo -220 -230 92 -3 -159 0'
    51='BugItGo -220 277 92 -3 -159 0'
    64='BugItGo -220 783 92 -3 -159 0'
    76='FOV 94'
    77='BugItGo -395 -257 92 3 -28 0'
    90='FOV 89'
    91='BugItGo -428 742 92 -4 -27 0'
}

# The three single-stroke lines change at different times. Visit each display
# on both sides of forming, in a single playthrough without seeking the shift.
Test-CellCamera 'Meter' 5 '-501 -830 92 -26 -171 0' 23 @{
    34='meter01a';46='meter03a';57='meter03b';71='meter01b';91='meter04a';112='meter04b'
} 26 @{
    35='BugItGo -501 195 92 -26 -171 0'
    59='BugItGo -501 -830 92 -26 -171 0'
    73='BugItGo -501 701 92 -26 -171 0'
}

# In the final stroke of a batch, follow the blank down, then advance the
# filled tray once into the nearby waiting bay and once into the cabinet.
Test-CellCamera 'Collector' 5 '-312 442 92 -14 20 0' 53 @{
    192='forkOut';195='forkDown';201='fiveUp'
} 44
# Four steps per second stay under the game's upper bound on frame time.
# Split the two camera angles to stay within the cmd.exe limit.
Test-CellCamera 'Transfer' 4 '-374 554 92 -16 4 0' 71 @{
    161='trayReady';171='trayMoving';183='trayQueued'
} 49
Test-CellCamera 'Recovery' 4 '-245 556 92 -29 38 0' 54 @{
    334='trayInside';344='trayClosed'
} 90
# Follow an ordinary 60-second trip with game time running continuously.
# Camera FOV is set only once so that changing angles cannot alter playback.
Test-CellCamera 'Loading' 4 '-205 -2489 92 -12 -169 0' 60 @{
    25='dockApproach';37='dockLift';52='dockReverse';61='dockBack';93='dockAisle'
} 27 @{
    39='BugItGo -762 -2805 92 -7 -9 0'
    54='BugItGo -815 -2850 92 -10 -34 0'
    71='BugItGo 0 -2154 92 -5 -90 0'
}
Test-CellCamera 'Dispatch' 4 '250 -2787 92 -11 -32 0' 61 @{
    109='dockCorner';134='dockArrival';145='dockSet';173='dockAway'
} 48 @{
    114='BugItGo 178 -2372 92 -8 -21 0'
    154='BugItGo 434 -2747 92 -8 57 0'
}
