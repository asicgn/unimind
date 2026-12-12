from typing import Any


def normalize_analysis_output(raw_output: Any, source_text: str) -> dict[str, Any]:
    if not isinstance(raw_output, dict):
        return {
            "summary": source_text[:200],
            "key_points": [],
            "action_items": [],
            "decisions": [],
            "missing_info": [],
        }

    summary = raw_output.get("summary")
    key_points = raw_output.get("key_points")
    action_items = raw_output.get("action_items")
    decisions = raw_output.get("decisions")
    missing_info = raw_output.get("missing_info")

    return {
        "summary": summary if isinstance(summary, str) and summary.strip() else source_text[:200],
        "key_points": key_points if isinstance(key_points, list) else [],
        "action_items": action_items if isinstance(action_items, list) else [],
        "decisions": decisions if isinstance(decisions, list) else [],
        "missing_info": missing_info if isinstance(missing_info, list) else [],
    }


def analyze_with_ai_service(text: str) -> dict[str, Any]:
    cleaned_text = text.strip()
    draft_result = {
        "summary": cleaned_text[:200],
        "key_points": [],
        "action_items": [],
        "decisions": [],
        "missing_info": [],
    }
    return normalize_analysis_output(draft_result, cleaned_text)