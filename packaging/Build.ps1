$ErrorActionPreference = 'Stop'
$projectRoot = Split-Path -Parent $PSScriptRoot
$python = Join-Path $projectRoot '.venv\Scripts\python.exe'
Push-Location $projectRoot
try {
    & $python -m PyInstaller --noconfirm StudyApp.spec
    if ($LASTEXITCODE -ne 0) { throw 'Falha ao gerar o executavel.' }
    foreach ($name in @('Install.ps1', 'Install.cmd', 'README.txt')) {
        Copy-Item -LiteralPath (Join-Path $PSScriptRoot $name) -Destination (Join-Path $projectRoot 'dist') -Force
    }
    Compress-Archive -Path 'dist\StudyApp', 'dist\Install.ps1', 'dist\Install.cmd', 'dist\README.txt' -DestinationPath 'dist\StudyApp-Windows.zip' -Force
    Write-Host 'Pacote criado em dist\StudyApp-Windows.zip'
} finally {
    Pop-Location
}
