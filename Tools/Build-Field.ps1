# Build native runtime using the installed UE toolchain or the workspace-local AutoSDK.
param(
    [ValidateSet('SafeFactoryUEEditor','SafeFactoryUE')][string]$Target = 'SafeFactoryUEEditor',
    [string]$UE = 'D:\Epic Games\UE_5.9',
    [int]$Parallel = 1
)
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
& (Join-Path $PSScriptRoot 'Set-ProjectTemp.ps1')
$sdk = Join-Path $root 'Saved\BuildKit\AutoSDK'
if (Test-Path -LiteralPath $sdk) { $env:UE_SDKS_ROOT = $sdk }
$env:DOTNET_CLI_TELEMETRY_OPTOUT = '1'
$p = Join-Path $root 'SafeFactoryUE.uproject'
& (Join-Path $UE 'Engine\Build\BatchFiles\Build.bat') $Target Win64 Development "-Project=$p" -WaitMutex -NoHotReloadFromIDE -NoUBA -NoXGE "-MaxParallelActions=$Parallel" -NoSharedPCH -NoPCH
if ($LASTEXITCODE -ne 0) {throw "Build $Target failed ($LASTEXITCODE)"}
