# One line install for Windows:
#   irm https://raw.githubusercontent.com/NuRichter/kazuha-cursors/main/install.ps1 | iex

$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'
$url = 'https://github.com/NuRichter/kazuha-cursors/releases/latest/download/Kazuha-Windows.zip'
$folder = Join-Path $env:LOCALAPPDATA 'Cursors\Kazuha-setup'

New-Item -ItemType Directory -Force $folder | Out-Null
Write-Host '  Downloading Kazuha (about 55 MB)...'
Invoke-WebRequest $url -OutFile "$folder\Kazuha-Windows.zip" -UseBasicParsing
Expand-Archive "$folder\Kazuha-Windows.zip" $folder -Force
Remove-Item "$folder\Kazuha-Windows.zip"
powershell -NoProfile -ExecutionPolicy Bypass -File "$folder\Kazuha-Windows\cursors\setup.ps1"
