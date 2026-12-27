$ErrorActionPreference = 'Stop'
Push-Location $PSScriptRoot
try {
    & .\build_windows.ps1
    if ($LASTEXITCODE -ne 0) { throw 'Application build failed' }
    $Compiler = Join-Path $PSScriptRoot 'installer-tools\compiler\ISCC.exe'
    if (-not (Test-Path -LiteralPath $Compiler)) { throw 'Install Inno Setup 6 and update the compiler path in this script.' }
    & $Compiler '.\installer\HANDPLAY.iss'
    if ($LASTEXITCODE -ne 0) { throw 'Installer build failed' }
} finally {
    Pop-Location
}
