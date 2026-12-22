$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
& powershell.exe -NoProfile -File .\Test-Windows.ps1
if ($LASTEXITCODE) { exit $LASTEXITCODE }
$python = '.venv\Scripts\python.exe'
& $python -m pip install '.[build]'
if ($LASTEXITCODE) { exit $LASTEXITCODE }
& $python -m PyInstaller --noconfirm --windowed --onedir --name Monetra --icon monetra\assets\Monetra.ico --collect-data monetra --collect-all rapidocr_onnxruntime --collect-all onnxruntime --collect-submodules uvicorn --hidden-import PySide6.QtQuick --hidden-import PySide6.QtQuickControls2 desktop.py
if ($LASTEXITCODE) { exit $LASTEXITCODE }
if (!(Test-Path dist\Monetra\Monetra.exe)) { throw 'Monetra.exe bulunamadi' }
