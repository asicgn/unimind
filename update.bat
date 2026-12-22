@echo off
chcp 65001 >nul
title UniMind Update
cd /d "%~dp0"
setlocal

echo === Updating UniMind from GitHub ===
echo.

where git >nul 2>nul
if errorlevel 1 (
  echo [ERROR] Git not found. Install it from https://git-scm.com/download/win
  pause & exit /b 1
)

rem --- 1) Stop if there are uncommitted changes, so nothing gets overwritten ---
for /f "delims=" %%i in ('git status --porcelain --untracked-files^=no') do (
  echo [STOP] You have uncommitted changes. Commit or stash them first:
  git status --short --untracked-files=no
  pause & exit /b 1
)

for /f "delims=" %%b in ('git rev-parse --abbrev-ref HEAD') do set "BRANCH=%%b"
for /f "delims=" %%h in ('git rev-parse HEAD') do set "OLD=%%h"
echo Branch: %BRANCH%

rem --- 2) Download the latest commits (fast-forward only, never creates merge commits) ---
echo [1/3] Pulling latest changes...
git pull --ff-only
if errorlevel 1 (
  echo [ERROR] git pull failed. Your branch and GitHub have diverged, or there is no
  echo         upstream branch. Ask the team or run "git status" to see what happened.
  pause & exit /b 1
)
for /f "delims=" %%h in ('git rev-parse HEAD') do set "NEW=%%h"

if "%OLD%"=="%NEW%" (
  echo         Already up to date.
) else (
  echo.
  echo New commits:
  git log --oneline %OLD%..%NEW%
)
echo.

rem --- 3) Python packages: only if requirements changed or venv is missing ---
set "PIP=0"
if not exist ".venv\Scripts\python.exe" (
  echo [2/3] Creating Python virtual environment...
  python -m venv .venv || (echo [ERROR] Could not create venv & pause & exit /b 1)
  set "PIP=1"
)
git diff --quiet %OLD% %NEW% -- backend/requirements.txt ai/requirements.txt || set "PIP=1"
if "%PIP%"=="1" (
  echo [2/3] Backend packages changed, installing...
  ".venv\Scripts\python.exe" -m pip install -q -r backend\requirements.txt || (echo [ERROR] pip install failed & pause & exit /b 1)
) else (
  echo [2/3] Backend packages unchanged, skipping download.
)

rem --- 4) Frontend packages: only if package files changed or node_modules is missing ---
set "NPM=0"
if not exist "frontend\node_modules" set "NPM=1"
git diff --quiet %OLD% %NEW% -- frontend/package.json frontend/package-lock.json || set "NPM=1"
if "%NPM%"=="1" (
  echo [3/3] Frontend packages changed, installing...
  pushd frontend
  call npm install --no-audit --no-fund || (popd & echo [ERROR] npm install failed & pause & exit /b 1)
  popd
) else (
  echo [3/3] Frontend packages unchanged, skipping download.
)

echo.
echo === Update complete ===
echo If the servers are running, close their windows and run start.bat again.
pause
