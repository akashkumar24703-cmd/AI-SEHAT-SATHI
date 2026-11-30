def _safe_fallback(data: dict) -> dict:
    """Build a plain, source-faithful summary; the live voice agent is Gemini Live."""
    fields = {
        "symptoms": data.get("symptoms") or "Not reported",
        "duration": data.get("duration") or "Not reported",
        "severity": data.get("severity") or "Not reported",
        "other_details": data.get("other_details") or "Not reported",
    }
    return {
        **fields,
        "summary_text": (
            f"Reported concern: {fields['symptoms']}. Duration: {fields['duration']}. "
            f"Severity: {fields['severity']}. Other details: {fields['other_details']}."
        ),
        "ai_used": False,
        "safety_note": "This is a record of what the user reported, not a diagnosis.",
    }


async def create_grounded_summary(data: dict, allow_ai: bool = False) -> dict:
    # Do not call a separate text model here. The primary AI conversation and
    # spoken replies use the Gemini Live voice agent. This deterministic
    # fallback remains for the optional typed accessibility path.
    return _safe_fallback(data)
