$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
if (!(Test-Path .venv\Scripts\python.exe)) {
    py -3.12 -m venv .venv
    if ($LASTEXITCODE) { exit $LASTEXITCODE }
}
$python = '.venv\Scripts\python.exe'
& $python -m pip install -e '.[test]'
if ($LASTEXITCODE) { exit $LASTEXITCODE }
$env:QT_QPA_PLATFORM = 'offscreen'
& $python -m unittest discover -s tests -v
exit $LASTEXITCODE
