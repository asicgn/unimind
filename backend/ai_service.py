"""Bridge between the backend and ai/ai_service.py (Gemini).

Responsibilities:
  1. Import and call the Gemini service.
  2. Normalize the response into the shape the frontend expects.
  3. Instead of SILENTLY swallowing errors, raise them with a clear message
     so the frontend can show the real cause to the user.
"""

import logging
import sys
from pathlib import Path
from typing import Any

logger = logging.getLogger("unimind.ai")

# Add the project root (unimind/) to the import path so `ai.ai_service` can be found
PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

_IMPORT_ERROR: Exception | None = None
try:
    from ai.ai_service import analyze_text as _gemini_analyze_text
except Exception as exc:  # missing package or an error in the module
    _gemini_analyze_text = None
    _IMPORT_ERROR = exc
    logger.error("Could not load the AI service: %s", exc)


class AIServiceError(Exception):
    """Raised when the AI analysis cannot be performed. `status_code` maps to the HTTP status."""

    def __init__(self, message: str, status_code: int = 502):
        super().__init__(message)
        self.status_code = status_code


ALLOWED_PRIORITIES = {"High", "Medium", "Low", "Not specified"}


def _clean_str_list(val: Any) -> list[str]:
    if not isinstance(val, list):
        return []
    return [str(item).strip() for item in val if str(item).strip()]


def _clean_action_items(val: Any) -> list[dict[str, str]]:
    """Keep every action item as a {task, owner, priority} dict.

    The previous version converted them to strings with str(), so the frontend
    always showed item.task / item.owner / item.priority as empty (undefined).
    """
    if not isinstance(val, list):
        return []

    items: list[dict[str, str]] = []
    for item in val:
        if isinstance(item, dict):
            task = str(item.get("task") or "").strip()
            owner = str(item.get("owner") or "").strip() or "Not specified"
            priority = str(item.get("priority") or "").strip()
        else:
            task, owner, priority = str(item).strip(), "Not specified", ""

        if not task:
            continue
        if priority not in ALLOWED_PRIORITIES:
            priority = "Not specified"
        items.append({"task": task, "owner": owner, "priority": priority})
    return items


def normalize_analysis_output(raw: Any, fallback_text: str) -> dict[str, Any]:
    if not isinstance(raw, dict):
        raise AIServiceError("The AI service returned a response in an unexpected format.")

    summary = raw.get("summary")
    if not isinstance(summary, str) or not summary.strip():
        summary = fallback_text.strip()

    return {
        "summary": summary.strip(),
        "key_points": _clean_str_list(raw.get("key_points")),
        "action_items": _clean_action_items(raw.get("action_items")),
        "decisions": _clean_str_list(raw.get("decisions")),
        "missing_info": _clean_str_list(raw.get("missing_info")),
    }


def analyze_text_safe(text: str) -> dict[str, Any]:
    if not text or not text.strip():
        raise ValueError("Input text cannot be empty.")

    if _gemini_analyze_text is None:
        raise AIServiceError(
            "Could not load the AI service. Run "
            "'pip install -r requirements.txt' in the backend folder. "
            f"(Details: {_IMPORT_ERROR})",
            status_code=503,
        )

    try:
        raw_result = _gemini_analyze_text(text)
    except EnvironmentError as exc:  # API key is missing
        raise AIServiceError(
            "GEMINI_API_KEY is not set. Create a .env file in the project root "
            "and add the line GEMINI_API_KEY=... (see .env.example).",
            status_code=503,
        ) from exc
    except Exception as exc:  # Gemini API / network / schema errors
        logger.exception("Gemini analysis failed")
        raise AIServiceError(f"Gemini analysis failed: {exc}") from exc

    return normalize_analysis_output(raw_result, text)


analyze_with_ai_service = analyze_text_safe
