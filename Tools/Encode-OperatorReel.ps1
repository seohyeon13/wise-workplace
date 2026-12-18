# Package the last successful, continuous PIE capture at its simulated game speed.
param([string]$FFmpeg)
$ErrorActionPreference='Stop'
$root=Split-Path -Parent $PSScriptRoot
if (!$FFmpeg) {
    $FFmpeg=Join-Path $root 'Saved\MediaTools\ffmpeg.exe'
    if (!(Test-Path -LiteralPath $FFmpeg)){ $FFmpeg=(Get-Command ffmpeg -CommandType Application).Source }
}
$report=Get-Content -LiteralPath (Join-Path $root 'Saved\operator-reel.log')
if ($report[-1] -ne 'PASSED') {throw 'No complete recording'}
$frames=$report[0]
$trace=Get-Content -LiteralPath (Join-Path $frames 'trace.json') -Raw | ConvertFrom-Json
$count=$trace.Count
if ($count -le 0 -or $count -ne @(Get-ChildItem -LiteralPath $frames -Filter '*.png').Count){throw 'Incomplete frames'}
$file=Join-Path $root 'Review\Operator-Motion.mp4'
& $FFmpeg -hide_banner -loglevel error -framerate 30 -i (Join-Path $frames '%04d.png') -frames:v $count -vf 'pad=ceil(iw/2)*2:ceil(ih/2)*2' -c:v libx264 -pix_fmt yuv420p -threads 3 -crf 17 -preset fast -movflags +faststart -an -y $file
if ($LASTEXITCODE -ne 0){throw 'Failed to encode the captured frames'}
$progress=& $FFmpeg -hide_banner -loglevel error -xerror -i $file -progress pipe:1 -nostats -f null -
if ($LASTEXITCODE -ne 0 -or !($progress -contains "frame=$count")){throw 'Decoded frame count does not match capture'}
& $FFmpeg -hide_banner -loglevel error -ss 0.96 -i $file -frames:v 1 -q:v 2 -y (Join-Path $root 'Review\Operator-Motion.jpg')
if ($LASTEXITCODE -ne 0){throw 'Failed to write the video cover'}
foreach ($still in @(@('Reversal','reversal',55),@('Passing','passing',47))) {
    $chapter=@($trace | Where-Object { $_.scene -eq $still[1] })
    if ($chapter.Count -le $still[2]){throw "Missing scene $($still[1])"}
    $source=Join-Path $frames ('{0:0000}.png' -f $chapter[$still[2]].i)
    & $FFmpeg -hide_banner -loglevel error -i $source -frames:v 1 -q:v 2 -y (Join-Path $root ("Review\Operator-"+$still[0]+".jpg"))
    if ($LASTEXITCODE -ne 0){throw "Missing preview for $($still[1])"}
}
$scenes=foreach ($section in $trace | Group-Object scene | Sort-Object { $_.Group[0].i }) {
    [ordered]@{scene=$section.Name;first=$section.Group[0].i;frames=$section.Count}
}
[ordered]@{fps=30;frames=$count;durationSeconds=[math]::Round($count/30,3);audio=$false;scenes=$scenes} |
    ConvertTo-Json -Depth 4 | Set-Content -LiteralPath (Join-Path $root 'Review\operator-reel.json') -Encoding utf8
Get-Item -LiteralPath $file | Select-Object Name,Length
Write-Output "$count rendered frames verified"
