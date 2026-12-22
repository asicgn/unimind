# UniMind AI Service

Analyzes messy lecture, meeting and project notes with the Gemini API and returns structured JSON.

## Setup (PowerShell, from the repository root)

```powershell
pip install -r ai/requirements.txt
$env:GEMINI_API_KEY = "your_key"   # or put it in a .env file at the repo root
python ai/ai_service.py
```

Never put the API key in the code or the Git repository.

## Usage in the backend

```python
from ai.ai_service import analyze_text

result = analyze_text("Ahmet will prepare the sample SQL queries.")
```

`analyze_text` returns a `dict`.

| Error | When |
|---|---|
| `ValueError` | Text is empty |
| `EnvironmentError` | API key is not set |
| `pydantic.ValidationError` | Model response does not match the schema |

API and connection errors are not caught here; the caller receives them.

## Output schema

All fields are required.

| Field | Type | Description |
|---|---|---|
| `summary` | string | 2-3 sentence summary |
| `key_points` | list of strings | Main ideas |
| `action_items` | list of objects | Tasks, `[]` if none |
| `decisions` | list of strings | Final decisions, `[]` if none |
| `missing_info` | list of strings | Missing or unclear details |

Each item in `action_items`:

| Field | Value |
|---|---|
| `task` | Task description |
| `owner` | Person responsible or "Not specified" |
| `priority` | "High", "Medium", "Low" or "Not specified" |

## Prompt rules

The prompt is in `SYSTEM_INSTRUCTION` in `ai_service.py`. Nothing may be invented, unknown owner and priority are "Not specified", and output is always in English.

## Test cases

1. Lecture note
2. Text without tasks or names
3. Very short text
4. Messy bullet list
5. Empty text (expects `ValueError`)

Pending: test with the 3 sample texts from the Customer Representative.
