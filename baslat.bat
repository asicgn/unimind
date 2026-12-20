@echo off
chcp 65001 >nul
title UniMind Kurulum ve Baslatma
cd /d "%~dp0"

echo === UniMind baslatiliyor ===
echo.

rem --- 1) Python ve Node kurulu mu? ---
where python >nul 2>nul
if errorlevel 1 (
  echo [HATA] Python bulunamadi. https://www.python.org/downloads/ adresinden kurun
  echo        ve kurulumda "Add python.exe to PATH" kutusunu isaretleyin.
  pause & exit /b 1
)
where npm >nul 2>nul
if errorlevel 1 (
  echo [HATA] Node.js bulunamadi. https://nodejs.org adresinden LTS surumunu kurun.
  pause & exit /b 1
)

rem --- 2) .env dosyasi (Gemini API anahtari) ---
if not exist ".env" (
  copy ".env.example" ".env" >nul
  echo [BILGI] .env dosyasi olusturuldu. Acilan Not Defteri'nde GEMINI_API_KEY
  echo         satirina anahtarinizi yazip kaydedin, sonra kapatin.
  notepad ".env"
)

rem --- 3) Backend: sanal ortam + paketler (ilk seferde biraz surer) ---
if not exist ".venv\Scripts\python.exe" (
  echo [1/3] Python sanal ortami olusturuluyor...
  python -m venv .venv || (echo [HATA] venv olusturulamadi & pause & exit /b 1)
)
echo [2/3] Backend paketleri kontrol ediliyor...
".venv\Scripts\python.exe" -m pip install -q -r backend\requirements.txt || (echo [HATA] pip kurulumu basarisiz & pause & exit /b 1)

rem --- 4) Frontend paketleri ---
if not exist "frontend\node_modules" (
  echo [3/3] Frontend paketleri kuruluyor...
  pushd frontend
  call npm install --no-audit --no-fund || (popd & echo [HATA] npm install basarisiz & pause & exit /b 1)
  popd
)

rem --- 5) Iki ayri pencerede baslat ---
start "UniMind Backend" cmd /k "cd /d "%~dp0backend" && "%~dp0.venv\Scripts\python.exe" -m uvicorn main:app --reload --port 8000"
start "UniMind Frontend" cmd /k "cd /d "%~dp0frontend" && npm run dev"

echo.
echo Backend : http://127.0.0.1:8000/docs
echo Frontend: http://localhost:5173
timeout /t 6 >nul
start "" http://localhost:5173
echo Durdurmak icin acilan iki pencereyi kapatin.
pause
