# Use installed binaries and archive each development test separately.
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$uat = 'D:\Epic Games\UE_5.9\Engine\Build\BatchFiles\RunUAT.bat'
$project = Join-Path $root 'SafeFactoryUE.uproject'
$archive = Join-Path $root ('Builds\' + (Get-Date -Format 'yyyyMMdd-HHmmss'))
& (Join-Path $PSScriptRoot 'Set-ProjectTemp.ps1')
$kit = Join-Path $root 'Saved\BuildKit\AutoSDK'
if (Test-Path -LiteralPath $kit) { $env:UE_SDKS_ROOT = $kit }
$env:uebp_LogFolder = Join-Path $root 'Saved\AutomationLogs'
$env:uebp_FinalLogFolder = $env:uebp_LogFolder
New-Item -ItemType Directory -Path $env:uebp_LogFolder -Force | Out-Null
if (!(Test-Path -LiteralPath (Join-Path $root 'Content\SafeFactory\Press\L_Press.umap'))) {throw 'L_Press missing'}
$field = Join-Path $root 'Content\FieldData'
$required = @('Campus.json','Campus.sfmesh','CampusInk.png','Campus.walk','Training.json','Cases.json','PressWatch.json','HandTools.png','Shots.json','Shots.sfmesh','ShotsInk.png','FloorAudio.json','FloorAudio.pcm','Debrief.sfrecap')
foreach ($area in @('Main','Port')) {
    foreach ($ext in @('.json','.sfmesh','.walk','.ground','.hands','.shift','Ink.png','Panels.png','Prints.png','Plan.png','Radar.png')) {
        $required += $area + $ext
    }
}
$required += 'Manual.json','TitleMark.png','HudGuideWorkshop.png','HudGuideMap.png','OperatorMask.bin'
$manual = Get-Content -LiteralPath (Join-Path $field 'Manual.json') -Raw -Encoding UTF8 | ConvertFrom-Json
foreach ($game in $manual.games.PSObject.Properties.Name) { $required += "Manual\$game.png" }
foreach ($case in 1..24) {
    $required += 'Cues\S{0:D2}.pose' -f $case
    $required += 'Cues\S{0:D2}.pcm' -f $case
}
foreach ($name in $required) {
    $p = Join-Path $field $name
    if (!(Test-Path -LiteralPath $p -PathType Leaf) -or (Get-Item -LiteralPath $p).Length -lt 5) {throw "Missing field data: $name"}
}
foreach ($name in @('Ink','Radar','Plume','Deck','Water','Enamel','Slab','Inlay','Lens','Relief','Shell','Bark','Leaves','Liquid','Street','Inspector')) {
    if (!(Test-Path -LiteralPath (Join-Path $root ('Content\SafeFactory\Field\M_Field'+$name+'.uasset')))) {throw "Missing Field material: $name"}
}
if (!(Test-Path -LiteralPath (Join-Path $root 'Content\SafeFactory\Field\T_InspectorPatch.uasset') -PathType Leaf)) {throw 'Missing inspector badge'}
$surface = Join-Path $root 'Content\SafeFactory\Field\Surfaces'
foreach ($tex in @('T_FieldThermal','T_FieldWaves','haejin_depth_1k',
         'T_Approach_diff_4k','worn_asphalt_diff_1k','worn_asphalt_arm_1k','worn_asphalt_nor_dx_1k',
         'river_small_rocks_diff_2k','river_small_rocks_nor_dx_2k',
         'coast_sand_rocks_02_diff_2k','seaside_rock_diff_2k','seaside_rock_nor_dx_2k',
         'rock_face_01_diff_2k','coastal_cliff_01_diff_2k','coast_rocks_02_diff_2k')) {
    if (!(Test-Path -LiteralPath (Join-Path $surface ($tex+'.uasset')) -PathType Leaf)) {throw "Missing surface $tex"}
}
foreach ($kind in @('Plane','Lime','Fir','Elm','Hazel','Holly','Fescue')) {
    $mesh = Join-Path $root ('Content\SafeFactory\Field\Grove\SM_Park_Grove'+$kind+'_L0.uasset')
    if (!(Test-Path -LiteralPath $mesh -PathType Leaf)) {throw "Missing grove mesh: $kind"}
}
& $uat BuildCookRun "-project=$project" -installed -noP4 -unattended -nocompile -nocompileuat -nocompileeditor -skipbuild -platform=Win64 -clientconfig=Development -map=/Game/SafeFactory/Press/L_Press -cook -stage -pak -prereqs -archive "-archivedirectory=$archive" -utf8output
if ($LASTEXITCODE -ne 0) {throw "BuildCookRun failed ($LASTEXITCODE)"}
Copy-Item -LiteralPath (Join-Path $PSScriptRoot 'Play-Windows.cmd') -Destination (Join-Path $archive 'Windows\Play-SafeFactory.cmd')
$target = Join-Path $archive 'Windows'
foreach ($name in @('START-HERE.txt')) {
    Copy-Item -LiteralPath (Join-Path $PSScriptRoot $name) -Destination (Join-Path $target $name)
}
foreach ($doc in @('Field-Guide.html','Field-References.md')) {
    Copy-Item -LiteralPath (Join-Path $root ('Review\'+$doc)) -Destination $target
}
$work = Join-Path $root 'Review\Field-Work.html'
if (Test-Path -LiteralPath $work) { Copy-Item -LiteralPath $work -Destination $target }
foreach ($name in $required) {
    $p = Join-Path $target ('SafeFactoryUE\Content\FieldData\'+$name)
    if (!(Test-Path -LiteralPath $p) -or (Get-Item -LiteralPath $p).Length -ne (Get-Item -LiteralPath (Join-Path $field $name)).Length) {throw "Missing or incomplete staged data: $name"}
}
foreach ($name in @('Arrival.sfgate','Departure.sfgate','DepartureInk.png','Driver.sfride','Veyron.sfcar','VisitorCall.pcm','VisitorCall.pose','VisitorRing.pcm')) {
    if (Test-Path -LiteralPath (Join-Path $target ('SafeFactoryUE\Content\FieldData\'+$name))) {throw "Retired site transfer data in package: $name"}
}
Write-Output "FIELD_ARCHIVE=$archive"
Get-ChildItem -LiteralPath $archive -Filter 'SafeFactoryUE.exe' -Recurse | Select-Object FullName
