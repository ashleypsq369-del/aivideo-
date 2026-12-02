param(
    [switch]$CheckOnly,
    [switch]$InstallFFmpeg,
    [switch]$WithWhisper
)

$ErrorActionPreference = 'Stop'
$project = Split-Path -Parent $PSScriptRoot
Set-Location -LiteralPath $project

function Invoke-Checked {
    param([string]$Command, [string[]]$Arguments)
    & $Command @Arguments
    if ($LASTEXITCODE -ne 0) {
        throw "$Command exited with code $LASTEXITCODE"
    }
}

if ($CheckOnly) {
    Invoke-Checked python @('tools/doctor.py')
    return
}

if ($InstallFFmpeg -and -not (Get-Command ffmpeg -ErrorAction SilentlyContinue)) {
    Invoke-Checked winget @('install', '--exact', '--id', 'Gyan.FFmpeg')
}

$venv = Join-Path $project '.venv'
$python = Join-Path $venv 'Scripts/python.exe'
if (-not (Test-Path -LiteralPath $python)) {
    Invoke-Checked python @('-m', 'venv', $venv)
}
Invoke-Checked $python @('-m', 'pip', 'install', '-r', 'requirements.txt', 'kokoro', 'soundfile', 'misaki[en]')
if ($WithWhisper) {
    Invoke-Checked $python @('-m', 'pip', 'install', 'faster-whisper')
}
Invoke-Checked $python @('tools/doctor.py')
