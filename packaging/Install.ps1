$ErrorActionPreference = 'Stop'
$source = Join-Path $PSScriptRoot 'StudyApp'
$target = Join-Path $env:LOCALAPPDATA 'Programs\StudyApp'
if (-not (Test-Path -LiteralPath (Join-Path $source 'StudyApp.exe'))) {
    throw 'StudyApp.exe nao encontrado. Extraia o ZIP completo antes de instalar.'
}
New-Item -ItemType Directory -Path $target -Force | Out-Null
Copy-Item -Path (Join-Path $source '*') -Destination $target -Recurse -Force
$shell = New-Object -ComObject WScript.Shell
$desktop = [Environment]::GetFolderPath('Desktop')
$startMenu = [Environment]::GetFolderPath('Programs')
foreach ($folder in @($desktop, $startMenu)) {
    $shortcut = $shell.CreateShortcut((Join-Path $folder 'StudyApp.lnk'))
    $shortcut.TargetPath = Join-Path $target 'StudyApp.exe'
    $shortcut.WorkingDirectory = $target
    $shortcut.IconLocation = (Join-Path $target 'StudyApp.exe') + ',0'
    $shortcut.Save()
}
Write-Host 'StudyApp instalado. Abra pelo atalho na area de trabalho.'
