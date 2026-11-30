"""Gemini vision-based reading of patient-uploaded prescriptions.

This service only transcribes visible prescription details. It must never infer
missing doses, recommend medicines, or turn an ambiguous mark into instructions.
"""
from __future__ import annotations

import json
import logging

from app.config import GEMINI_API_KEY, GEMINI_API_VERSION, GEMINI_TEXT_MODEL


PRESCRIPTION_PROMPT = """You are a careful document-reading assistant for SehatSaathi AI.
Read the attached prescription image or PDF and return ONLY valid JSON with this exact shape:
{
  "document_type": "prescription | not_a_prescription | unclear",
  "patient_name": "string or Not clearly visible",
  "doctor_name": "string or Not clearly visible",
  "date": "string or Not clearly visible",
  "medications": [
    {
      "name": "medicine name exactly as visible, or Not clearly readable",
      "strength": "strength exactly as visible, or Not clearly visible",
      "dose": "dose exactly as written, or Not clearly visible",
      "route": "route exactly as written, or Not clearly visible",
      "frequency": "frequency exactly as written, or Not clearly visible",
      "timing": "timing exactly as written, or Not clearly visible",
      "duration": "duration exactly as written, or Not clearly visible",
      "instructions": "other medicine-specific instructions exactly as visible, or Not clearly visible",
      "confidence": "high | medium | low",
      "uncertain_parts": ["specific unclear words or marks"]
    }
  ],
  "other_instructions": ["only clearly visible instructions"],
  "unreadable_parts": ["specific portions that cannot be read reliably"]
}

STRICT RULES:
- Transcribe only what is visibly present. Do not guess, autocomplete, expand abbreviations, calculate, or infer anything.
- Never recommend a medicine, diagnosis, treatment, dose, schedule, or change to treatment.
- Do not assume a blank field means a particular value. Use "Not clearly visible".
- If handwriting or a medicine name/dose is uncertain, mark confidence low and describe the uncertainty. Do not silently choose the most likely interpretation.
- If the document is not a prescription, say so in document_type and do not invent medication entries.
- The result is an AI reading aid, not verified medical instructions. A person must compare every field with the original and ask a qualified healthcare professional about anything unclear.
"""


async def analyze_prescription(content: bytes, mime_type: str) -> dict:
    """Use Gemini's multimodal input to read a prescription file."""
    if not GEMINI_API_KEY:
        raise RuntimeError("Gemini is not configured. Add GEMINI_API_KEY to the server .env file.")

    try:
        from google import genai
        from google.genai import types
    except ImportError as exc:  # pragma: no cover - covered by deployment config
        raise RuntimeError("Gemini SDK missing. Install the project requirements.") from exc

    client = genai.Client(
        api_key=GEMINI_API_KEY,
        http_options=types.HttpOptions(api_version=GEMINI_API_VERSION),
    )
    try:
        response = await client.aio.models.generate_content(
            model=GEMINI_TEXT_MODEL,
            contents=[PRESCRIPTION_PROMPT, types.Part.from_bytes(data=content, mime_type=mime_type)],
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                temperature=0,
                max_output_tokens=4096,
            ),
        )
        raw = response.text or "{}"
        try:
            result = json.loads(raw)
        except json.JSONDecodeError as exc:
            logging.warning("Gemini returned invalid prescription JSON")
            raise RuntimeError("AI could not read the prescription reliably. Try a clearer scan or photo.") from exc
    finally:
        await client.aio.aclose()

    if not isinstance(result, dict):
        raise RuntimeError("AI returned an unsupported prescription format. Please try again.")

    # Normalize untrusted model output to the small schema consumed by the UI.
    medications = result.get("medications") if isinstance(result.get("medications"), list) else []
    clean_meds = []
    for medicine in medications[:30]:
        if not isinstance(medicine, dict):
            continue
        clean_meds.append({
            key: str(medicine.get(key) or "Not clearly visible")[:500]
            for key in ("name", "strength", "dose", "route", "frequency", "timing", "duration", "instructions", "confidence")
        } | {
            "uncertain_parts": [str(item)[:250] for item in (medicine.get("uncertain_parts") or [])[:20]]
            if isinstance(medicine.get("uncertain_parts"), list) else []
        })

    return {
        "document_type": str(result.get("document_type") or "unclear")[:80],
        "patient_name": str(result.get("patient_name") or "Not clearly visible")[:200],
        "doctor_name": str(result.get("doctor_name") or "Not clearly visible")[:200],
        "date": str(result.get("date") or "Not clearly visible")[:100],
        "medications": clean_meds,
        "other_instructions": [str(item)[:500] for item in (result.get("other_instructions") or [])[:30]]
        if isinstance(result.get("other_instructions"), list) else [],
        "unreadable_parts": [str(item)[:500] for item in (result.get("unreadable_parts") or [])[:30]]
        if isinstance(result.get("unreadable_parts"), list) else [],
        "needs_human_review": True,
    }


def format_prescription_analysis(analysis: dict) -> str:
    """Create a plain-text, editable review view from structured AI output."""
    lines = [
        f"Document: {analysis.get('document_type', 'unclear')}",
        f"Patient: {analysis.get('patient_name', 'Not clearly visible')}",
        f"Prescriber: {analysis.get('doctor_name', 'Not clearly visible')}",
        f"Date: {analysis.get('date', 'Not clearly visible')}",
        "",
    ]
    medications = analysis.get("medications") or []
    if medications:
        lines.append("MEDICINES — compare every field with the original")
        for index, medicine in enumerate(medications, 1):
            lines.extend([
                f"{index}. {medicine.get('name', 'Not clearly readable')}",
                f"   Strength: {medicine.get('strength', 'Not clearly visible')}",
                f"   Dose as written: {medicine.get('dose', 'Not clearly visible')}",
                f"   Route: {medicine.get('route', 'Not clearly visible')}",
                f"   Frequency: {medicine.get('frequency', 'Not clearly visible')}",
                f"   Timing: {medicine.get('timing', 'Not clearly visible')}",
                f"   Duration: {medicine.get('duration', 'Not clearly visible')}",
                f"   Other instructions: {medicine.get('instructions', 'Not clearly visible')}",
                f"   AI confidence: {medicine.get('confidence', 'Not provided')}",
            ])
            uncertain = medicine.get("uncertain_parts") or []
            if uncertain:
                lines.append("   Unclear: " + "; ".join(uncertain))
            lines.append("")
    else:
        lines.append("No medicine details could be reliably extracted.")

    other = analysis.get("other_instructions") or []
    if other:
        lines.append("OTHER VISIBLE INSTRUCTIONS")
        lines.extend(f"- {item}" for item in other)
        lines.append("")
    unreadable = analysis.get("unreadable_parts") or []
    if unreadable:
        lines.append("NEEDS HUMAN REVIEW")
        lines.extend(f"- {item}" for item in unreadable)
        lines.append("")
    lines.append("IMPORTANT: AI reading only. Compare the medicine name, dose and timing with the original prescription. Do not use unclear details to create a reminder; ask a qualified healthcare professional.")
    return "\n".join(lines)[:12000]
