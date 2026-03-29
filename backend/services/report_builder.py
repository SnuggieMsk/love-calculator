from backend.models import CompatibilityReport


def validate_report(raw: dict) -> dict:
    """Validate and fill in any missing fields in the report."""
    defaults = {
        "overall_score": 50,
        "category_scores": {},
        "strengths": [],
        "challenges": [],
        "advice": [],
        "detailed_perspectives": [],
        "observer_insights": [],
        "risk_factors": [],
        "fun_summary": "Love is a beautiful mystery!"
    }
    for key, default in defaults.items():
        if key not in raw or raw[key] is None:
            raw[key] = default

    raw["overall_score"] = max(0, min(100, int(raw["overall_score"])))

    if isinstance(raw["category_scores"], dict):
        raw["category_scores"] = {
            k: max(0, min(100, int(v)))
            for k, v in raw["category_scores"].items()
        }

    return raw
