# Launch the packaged game via its normal scripts. No modified map, no PIE-only state.
param([Parameter(Mandatory=$true)][ValidatePattern('^[0-9]{8}-[0-9]{6}$')][string]$Build,
      [ValidateSet('All','Entrance','Inside','Outside','Exit','Walk','Map','Assembly','Office','Press','Live')][string]$Only='All',
      [switch]$RootLaunch)
$ErrorActionPreference='Stop'
$root=Split-Path -Parent $PSScriptRoot
$folder=Join-Path $root "Review\Operator-$Build\Campus"
& (Join-Path $PSScriptRoot 'Set-ProjectTemp.ps1')
New-Item -ItemType Directory -Path $folder -Force|Out-Null
function Test-CampusInput {
    param([string]$Name,[string]$Start,[int]$Seconds,[hashtable]$Commands,[string[]]$Expect,[int]$Rate=24)
    if($Only -ne 'All' -and $Only -ne $Name){return}
    $launcher=if($RootLaunch){Join-Path $root "Play-$Start.cmd"}else{Join-Path $root "Builds\$Build\Windows\Play-$Start.cmd"}
    $log=Join-Path $root "Saved\Logs\Operator-$Build-Yard$Name.log"
    $queue=@('t.MaxFPS 50',"t.OverrideFPS $Rate",'DisableAllScreenMessages')
    $files=@()
    # BugItGo implicitly enables ghost movement. Restore the normal capsule
    # and CharacterMovement before any press, camera test, or door operation.
    foreach($frame in @($Commands.Keys)){
        if ($Commands[$frame].StartsWith('BugItGo ')){
            if ($Commands.ContainsKey($frame+1)){throw "No room for Walk after $frame"}
            $Commands[($frame+1)]='Walk'
        }
    }
    foreach($frame in ($Commands.Keys|Sort-Object)){
        $line=$Commands[$frame]
        if($line.StartsWith('@')){
            $picture=(Join-Path $folder ($line.Substring(1)+'.png')).Replace('\','/')
            $files+=$picture
            $line="Shot filename=$picture -nosuffix"
        }
        $queue+=('DEFER '*$frame)+$line
    }
    $exec='-ExecCmds='+($queue -join ',')
    if ($exec.Length -gt 6890) {throw "Too many deferred console commands for $Name ($($exec.Length))"}
    $started=Get-Date
    & $launcher -unattended -windowed -ResX=1280 -ResY=720 -d3d11 -NoSplash -NoSound "-seconds=$Seconds" "-UserDir=$root\Saved\GameCampus" "-abslog=$log" "$exec"
    if ($LASTEXITCODE -ne 0) {throw "Packaged game exited with $LASTEXITCODE"}
    $content=Get-Content -LiteralPath $log -Raw
    if ($content -match 'Fatal error:|Blueprint Runtime Error|Accessed None|: Error:|Failed to compile Material|Command not recognized: BugItGo|S01_PANEL_OFFLINE|SF_DOOR_CANCEL|is not movable|Mobility of .* has to be') {throw "Runtime error, see $log"}
    if ($Start -ne 'Campus' -and $Name -ne 'Map' -and $content.Contains('SF_CAMPUS_GATE')){throw "Unexpected gate start $Name"}
    if ($Name -eq 'Press' -and $content.Contains('SF_DOOR_')) {throw 'A door consumed a machine command'}
    if ($Name -ne 'Press' -and $content -match 'S01_REQUEST[56]') {throw 'A machine consumed a door command'}
    if($Name -eq 'Live'){
        $read=[regex]::Match($content,'\.LastX = (-?[0-9.]+)')
        if (!$read.Success -or [double]$read.Groups[1].Value -gt -1420.){throw 'Walk from spawn did not cross west door'}
    }
    $current=0
    foreach($tok in (@('OP_READY')+$Expect+@('LogExit: Exiting.'))){
        $found=$content.IndexOf($tok,$current)
        if($found -lt 0){throw "$log missing ordered event $tok"}
        $current=$found+$tok.Length
    }
    foreach($f in $files){
        $picture=Get-Item -LiteralPath $f
        if ($picture.LastWriteTime -lt $started -or $picture.Length -lt 30000){throw "Missing new frame $f"}
    }
    Write-Output "Passed $Name with $($files.Count) views"
}
$open=@('SF_DOOR_APPROACH','SF_DOOR_GRASP','SF_DOOR_SLIDE','SF_DOOR_OPEN')
$close=@('SF_DOOR_APPROACH','SF_DOOR_BUTTON','SF_DOOR_SLIDE','SF_DOOR_CLOSED')
# Move from the actual starting station using only A, E and W. No placement command.
Test-CampusInput 'Live' 'SafeFactory' 15 @{
    11='Input.+key A';64='Input.-key A';68='@westReady';70='Input.+key E';71='Input.-key E'
    88='@westHand';108='Input.+key W';139='Input.-key W';146='@westOutside';147='getall BP_FloorOperator_C LastX'
} $open 12
Test-CampusInput 'Entrance' 'Campus' 6 @{
    20='@gate';25='Input.+key M';26='Input.-key M';35='@plan'
    39='Input.+key G';40='Input.-key G';60='@back'
    63='Input.+key G';64='Input.-key G';79='Input.+key V';80='Input.-key V';104='@gateEye'
} @('SF_CAMPUS_GATE','SF_MAP_OPEN','SF_CAMPUS_SHOP','SF_CAMPUS_GATE','OP_FIRST')
Test-CampusInput 'Inside' 'SafeFactory' 7 @{
    12='BugItGo 1065 1100 93 -6 0 0';27='@ready';30='Input.+key E';32='Input.-key E'
    46='@align';60='@reach';67='@grasp';73='@slide';82='@release';101='@open'
    106='Input.+key W';143='Input.-key W';151='@outside'
} $open
Test-CampusInput 'Outside' 'SafeFactory' 7 @{
    6='Input.+key V';7='Input.-key V'
    14='BugItGo 1399 1100 93 -7 180 0';27='@front';30='Input.+key E';32='Input.-key E'
    58='@reachEye';67='@graspEye';73='@slideEye';82='@releaseEye';101='@openEye'
    106='Input.+key W';139='Input.-key W';148='@insideEye'
} (@('OP_FIRST')+$open)
Test-CampusInput 'Exit' 'SafeFactory' 9 @{
    8='Input.+key V';9='Input.-key V';13='BugItGo 1302 1097 93 -6 180 0'
    20='Input.+key E';21='Input.-key E';71='@opened'
    74='Input.+key E';76='Input.-key E';102='@button';109='@closing';142='@closed'
} (@('OP_FIRST')+$open+$close)
Test-CampusInput 'Walk' 'SafeFactory' 8 @{
    12='BugItGo -1163 1100 94 -5 180 0';22='Input.+key E';24='Input.-key E'
    70='BugItGo -1232 1100 93 -5 180 0';78='Input.+key E';79='Input.-key E'
    88='@occupied';89='Input.+key W';126='Input.-key W';140='@crossing'
} ($open+@('SF_DOOR_OCCUPIED'))
Test-CampusInput 'Map' 'SafeFactory' 7 @{
    18='@start';21='Input.+key M';22='Input.-key M';33='@planShop'
    39='Input.+key M';40='Input.-key M';44='Input.+key G';46='Input.-key G'
    67='Input.+key H';68='Input.-key H';86='@campus'
    92='BugItGo 3294 4947 94 -6 27 0';119='@garden'
} @('SF_MAP_OPEN','SF_MAP_CLOSED','SF_CAMPUS_GATE')
Test-CampusInput 'Assembly' 'SafeFactory' 8 @{
    6='Input.+key V';7='Input.-key V';12='BugItGo -3540 1100 93 -7 180 0'
    31='@assemblyFront';33='Input.+key E';34='Input.-key E';76='@assemblyHand'
    99='Input.+key W';131='Input.-key W';147='BugItGo -4280 1060 96 -9 -119 0';162='@assembly'
} (@('OP_FIRST')+$open)
Test-CampusInput 'Office' 'SafeFactory' 8 @{
    11='BugItGo 3520 1100 92 -7 0 0';30='Input.+key E';31='Input.-key E'
    68='@officeHand';74='@officeSlide';103='Input.+key W';147='Input.-key W';158='@lobby'
} $open
Test-CampusInput 'Press' 'SafeFactory' 22 @{
    5='Input.+key V';6='Input.-key V';10='BugItGo -244 -485 92 -6 11 0'
    20='Input.+key E';21='Input.-key E';53='@hold5';57='Input.+key E';58='Input.-key E'
    62='BugItGo -242 441 92 -7 25 0';70='Input.+key E';71='Input.-key E'
    139='@hold6';145='Input.+key E';146='Input.-key E'
} @('OP_FIRST','S01_REQUEST5','S01_HOLD5','S01_RESTART5','S01_REQUEST6','S01_HOLD6','S01_RESTART6') 8
