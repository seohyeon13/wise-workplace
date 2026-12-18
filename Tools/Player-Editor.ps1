# Run one editor at a time on this machine. The project session closes on "done".
param([switch]$Author)
$ErrorActionPreference='Stop'
$root=Split-Path -Parent $PSScriptRoot
if (Get-Process UnrealEditor,UnrealEditor-Cmd -ErrorAction SilentlyContinue) {throw 'Editor already open'}
& (Join-Path $PSScriptRoot 'Set-ProjectTemp.ps1')
$editor='D:\Epic Games\UE_5.9\Engine\Binaries\Win64\UnrealEditor.exe'
$arguments=@("$root\SafeFactoryUE.uproject","-ExecutePythonScript=$root\Tools\surface_session.py",
    '-d3d11','-norhithread','-windowed','-unattended','-NoSplash','-NoSound','-NoP4','-NoAnalytics',
    '-NoLiveCoding','-NoRestoreOpenAssetTabs','-NoCrashDialog','-NoAutoSave','-log=Player.log',
    '-ExecCmds="t.MaxFPS 16"')
$options='-ini:Engine:[ConsoleVariables]:Interchange.FeatureFlags.Import.FBX=False'
if (!$Author -and ((Get-CimInstance Win32_OperatingSystem).TotalVisibleMemorySize * 1KB) -lt 9GB) {
    # The OS reports KiB. Leave room for the editor on integrated graphics.
    $reserve=[Math]::Max(1,[Environment]::ProcessorCount-2)
    $options+=",[DevOptions.Shaders]:NumUnusedShaderCompilingThreads=$reserve"
}
$arguments+=$options
if ($Author) {
    $arguments=$arguments.Where({$_ -notin @('-d3d11','-norhithread')})
    $arguments=@($arguments[0],'/Engine/Maps/Entry','-nullrhi','-NoLoadStartupPackages')+$arguments[1..($arguments.Count-1)]
}
$task=Start-Process -FilePath $editor -ArgumentList $arguments -WorkingDirectory $root -WindowStyle Hidden -PassThru -Wait
exit $task.ExitCode
