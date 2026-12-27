$ErrorActionPreference = 'Stop'
$Python = Join-Path $PSScriptRoot '.venv\Scripts\python.exe'
if (-not (Test-Path -LiteralPath $Python)) { throw 'Create .venv and install requirements-dev.txt first.' }
Push-Location $PSScriptRoot
try {
    & $Python -m pytest -q
    if ($LASTEXITCODE -ne 0) { throw 'Tests failed.' }
    & $Python -m PyInstaller --noconfirm --onedir --windowed --distpath 'dist\eco' --workpath 'build\eco' --name HANDPLAY --collect-all mediapipe --add-data 'assets;assets' main.py
    if ($LASTEXITCODE -ne 0) { throw 'PyInstaller failed.' }
    $Report = Join-Path $PSScriptRoot 'dist\eco\runtime-check.json'
    $Process = Start-Process -FilePath (Join-Path $PSScriptRoot 'dist\eco\HANDPLAY\HANDPLAY.exe') -ArgumentList @('--self-test', ('"' + $Report + '"')) -WindowStyle Hidden -Wait -PassThru
    if ($Process.ExitCode -ne 0 -or -not (Test-Path -LiteralPath $Report)) { throw 'Packaged runtime check failed.' }
    Get-Content -LiteralPath $Report
} finally {
    Pop-Location
}
