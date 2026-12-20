import os
import sys
from pathlib import Path
from typing import Any

# Proje kökünü (unimind/) import yoluna ekle ki `ai.ai_service` her yerden bulunsun
PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

try:
    from ai.ai_service import analyze_text as _gemini_analyze_text
except Exception:
    _gemini_analyze_text = None


REQUIRED_KEYS = (
    "summary",
    "key_points",
    "action_items",
    "decisions",
    "missing_info",
)


def _fallback_analysis(text: str) -> dict[str, Any]:
    cleaned = " ".join(text.strip().split())
    summary = cleaned[:240] + ("..." if len(cleaned) > 240 else "")
    return {
        "summary": summary,
        "key_points": [],
        "action_items": [],
        "decisions": [],
        "missing_info": [],
    }


def normalize_analysis_output(raw: Any, fallback_text: str) -> dict[str, Any]:
    if not isinstance(raw, dict):
        return _fallback_analysis(fallback_text)

    summary = raw.get("summary")
    if not isinstance(summary, str) or not summary.strip():
        summary = fallback_text.strip()

    normalized: dict[str, Any] = {"summary": summary.strip()}
    for key in ("key_points", "action_items", "decisions", "missing_info"):
        val = raw.get(key)
        if isinstance(val, list):
            normalized[key] = [str(item).strip() for item in val if str(item).strip()]
        else:
            normalized[key] = []
    return normalized


def analyze_text_safe(text: str) -> dict[str, Any]:
    if not text or not text.strip():
        raise ValueError("Input text cannot be empty.")

    if _gemini_analyze_text is None:
        return _fallback_analysis(text)

    try:
        raw_result = _gemini_analyze_text(text)
        return normalize_analysis_output(raw_result, text)
    except Exception:
        return _fallback_analysis(text)

analyze_with_ai_service = analyze_text_safe
