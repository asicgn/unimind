@echo off
chcp 65001 >nul
title UniMind Setup and Start
cd /d "%~dp0"

echo === Starting UniMind ===
echo.

rem --- 1) Are Python and Node installed? ---
where python >nul 2>nul
if errorlevel 1 (
  echo [ERROR] Python not found. Install it from https://www.python.org/downloads/
  echo         and tick "Add python.exe to PATH" during setup.
  pause & exit /b 1
)
where npm >nul 2>nul
if errorlevel 1 (
  echo [ERROR] Node.js not found. Install the LTS version from https://nodejs.org
  pause & exit /b 1
)

rem --- 2) .env file (Gemini API key) ---
if not exist ".env" (
  copy ".env.example" ".env" >nul
  echo [INFO] .env file created. In the Notepad window, put your key on the
  echo        GEMINI_API_KEY line, save it and close Notepad.
  notepad ".env"
)

rem --- 3) Backend: virtual environment + packages (slower the first time) ---
if not exist ".venv\Scripts\python.exe" (
  echo [1/3] Creating Python virtual environment...
  python -m venv .venv || (echo [ERROR] Could not create venv & pause & exit /b 1)
)
echo [2/3] Checking backend packages...
".venv\Scripts\python.exe" -m pip install -q -r backend\requirements.txt || (echo [ERROR] pip install failed & pause & exit /b 1)

rem --- 4) Frontend packages ---
if not exist "frontend\node_modules" (
  echo [3/3] Installing frontend packages...
  pushd frontend
  call npm install --no-audit --no-fund || (popd & echo [ERROR] npm install failed & pause & exit /b 1)
  popd
)

rem --- 5) Start both servers in separate windows ---
start "UniMind Backend" cmd /k "cd /d "%~dp0backend" && "%~dp0.venv\Scripts\python.exe" -m uvicorn main:app --reload --port 8000"
start "UniMind Frontend" cmd /k "cd /d "%~dp0frontend" && npm run dev"

echo.
echo Backend : http://127.0.0.1:8000/docs
echo Frontend: http://localhost:5173
timeout /t 6 >nul
start "" http://localhost:5173
echo To stop, close the two server windows.
pause
