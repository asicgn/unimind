"""Backend ile ai/ai_service.py (Gemini) arasindaki kopru.

Gorevi:
  1. Gemini servisini import etmek ve cagirmak.
  2. Gelen cevabi frontend'in bekledigi sekle getirmek (normalize).
  3. Hata olursa SESSIZCE yutmak yerine anlasilir bir mesajla yukari iletmek,
     boylece frontend kullaniciya gercek sebebi gosterebilir.
"""

import logging
import sys
from pathlib import Path
from typing import Any

logger = logging.getLogger("unimind.ai")

# Proje kokunu (unimind/) import yoluna ekle ki `ai.ai_service` her yerden bulunsun
PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

_IMPORT_ERROR: Exception | None = None
try:
    from ai.ai_service import analyze_text as _gemini_analyze_text
except Exception as exc:  # paket eksikse veya dosyada hata varsa
    _gemini_analyze_text = None
    _IMPORT_ERROR = exc
    logger.error("AI servisi yuklenemedi: %s", exc)


class AIServiceError(Exception):
    """AI analizi yapilamadiginda firlatilir. `status_code` HTTP koduna karsilik gelir."""

    def __init__(self, message: str, status_code: int = 502):
        super().__init__(message)
        self.status_code = status_code


ALLOWED_PRIORITIES = {"High", "Medium", "Low", "Not specified"}


def _clean_str_list(val: Any) -> list[str]:
    if not isinstance(val, list):
        return []
    return [str(item).strip() for item in val if str(item).strip()]


def _clean_action_items(val: Any) -> list[dict[str, str]]:
    """action_items icindeki her ogeyi {task, owner, priority} sozlugu olarak korur.

    Onceki surum bunlari str() ile metne ceviriyordu; bu yuzden frontend'de
    item.task / item.owner / item.priority hep bos (undefined) gorunuyordu.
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
        raise AIServiceError("AI servisi beklenmeyen formatta cevap dondu.")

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
            "AI servisi yuklenemedi. Backend klasorunde "
            "'pip install -r requirements.txt' calistirin. "
            f"(Detay: {_IMPORT_ERROR})",
            status_code=503,
        )

    try:
        raw_result = _gemini_analyze_text(text)
    except EnvironmentError as exc:  # API anahtari yok
        raise AIServiceError(
            "GEMINI_API_KEY tanimli degil. Proje kokunde .env dosyasi olusturup "
            "GEMINI_API_KEY=... satirini ekleyin (.env.example'a bakin).",
            status_code=503,
        ) from exc
    except Exception as exc:  # Gemini API / ag / sema hatalari
        logger.exception("Gemini analizi basarisiz")
        raise AIServiceError(f"Gemini analizi basarisiz: {exc}") from exc

    return normalize_analysis_output(raw_result, text)


analyze_with_ai_service = analyze_text_safe
