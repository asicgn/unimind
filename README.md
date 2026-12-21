# UniMind
AI-Powered Unstructured Note & Source Organizer

UniMind turns messy lecture, meeting and project notes into a structured summary,
key points, action items (with owner and priority), decisions and missing information.

## Setup and Run (Windows / PowerShell)

Requirements: Python 3.10+, Node.js 20+ and a Gemini API key.

### Easiest way
Double-click `start.bat`. It checks Python/Node, creates `.env`, installs the
packages and starts both servers. To set things up manually, follow the steps below.

To get the team's latest changes later, double-click `update.bat`. It pulls from
GitHub and re-installs packages only when their files changed.

### 1) API key
Copy `.env.example` to `.env` in the project root and add your key:

```powershell
copy .env.example .env
notepad .env
```

`.env` is listed in `.gitignore`, so it is never pushed to GitHub.

### 2) Backend (FastAPI) - terminal 1

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r backend\requirements.txt
cd backend
uvicorn main:app --reload --port 8000
```

Check: http://127.0.0.1:8000/health returns `{"status":"ok"}`. API docs: http://127.0.0.1:8000/docs

### 3) Frontend (React + Vite) - terminal 2

```powershell
cd frontend
npm install
npm run dev
```

Open http://localhost:5173 in your browser.

### Common errors

| Message on screen | Cause / Fix |
|---|---|
| "Could not connect to the backend server" | The backend is not running. Check step 2. |
| "Could not load the AI service" | `pip install -r backend\requirements.txt` was not run. |
| "GEMINI_API_KEY is not set" | There is no `.env` in the root, or the key is empty. |
| "Gemini analysis failed: ..." | Invalid key, quota exceeded or no internet. Details are in the message. |
