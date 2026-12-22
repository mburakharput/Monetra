@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  py -3.12 -m venv .venv
  if errorlevel 1 goto fail
)
".venv\Scripts\python.exe" -c "import sqlalchemy,alembic,pydantic,defusedxml,httpx,PySide6,PIL,fastapi,uvicorn,qrcode,openpyxl,reportlab,rapidocr_onnxruntime,cv2,multipart" >nul 2>&1
if errorlevel 1 (
  ".venv\Scripts\python.exe" -m pip install -e .
  if errorlevel 1 goto fail
)
".venv\Scripts\python.exe" -m monetra
if errorlevel 1 goto fail
exit /b 0
:fail
echo Monetra baslatilamadi. Python 3.12 ve kurulum hatalarini kontrol edin.
pause
exit /b 1
