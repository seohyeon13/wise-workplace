# Keep Unreal and its child processes on the project drive for this session.
$ErrorActionPreference = 'Stop'
$dir = [IO.Directory]::CreateDirectory((Join-Path (Split-Path -Parent $PSScriptRoot) 'Saved\Tmp'))
$env:TEMP = $dir.FullName
$env:TMP = $env:TEMP
$env:TMPDIR = $env:TEMP
$env:SQLITE_TMPDIR = $env:TEMP
