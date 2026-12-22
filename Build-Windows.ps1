param([switch]$Installer)
$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
& powershell.exe -NoProfile -File .\Test-Windows.ps1
if ($LASTEXITCODE) { exit $LASTEXITCODE }
$python = '.venv\Scripts\python.exe'
& $python -m pip install '.[build]'
if ($LASTEXITCODE) { exit $LASTEXITCODE }
& $python -m PyInstaller --noconfirm --windowed --onedir --name Monetra --icon monetra\assets\Monetra.ico --collect-data monetra --hidden-import sqlalchemy.dialects.sqlite.pysqlite --hidden-import alembic.ddl.sqlite --collect-all rapidocr_onnxruntime --collect-all onnxruntime --collect-submodules uvicorn --hidden-import PySide6.QtQuick --hidden-import PySide6.QtQuickControls2 desktop.py
if ($LASTEXITCODE) { exit $LASTEXITCODE }
if (!(Test-Path dist\Monetra\Monetra.exe)) { throw 'Monetra.exe bulunamadi' }
if ($Installer) {
    $compiler = Get-Command ISCC.exe -ErrorAction SilentlyContinue
    if (!$compiler) { throw 'Inno Setup 6 ISCC.exe must be on PATH.' }
    $version = & $python -c 'import monetra; print(monetra.__version__)'
    if ($LASTEXITCODE -or $version -notmatch '^\d+\.\d+\.\d+$') { throw 'Invalid version' }
    & $compiler.Source "/DAppVersion=$version" .\Monetra.iss
    if ($LASTEXITCODE) { exit $LASTEXITCODE }
    if (!(Test-Path "dist\Monetra-$version-Setup-x64.exe")) { throw 'Installer missing' }
}
