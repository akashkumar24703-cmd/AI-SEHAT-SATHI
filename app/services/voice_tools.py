"""Gemini Live tool declarations and safe confirmation helpers."""
from __future__ import annotations

import re
import unicodedata


def build_voice_tools(types):
    """Return server-executed function declarations for the patient voice agent."""
    S = types.Schema
    T = types.Type

    def string(description: str, enum=None):
        values = {"type": T.STRING, "description": description}
        if enum:
            values["enum"] = enum
        return S(**values)

    def integer(description: str):
        return S(type=T.INTEGER, description=description)

    def boolean(description: str):
        return S(type=T.BOOLEAN, description=description)

    def array_string(description: str):
        return S(type=T.ARRAY, description=description, items=S(type=T.STRING))

    def declaration(name: str, description: str, properties=None, required=None):
        return types.FunctionDeclaration(
            name=name,
            description=description,
            parameters=S(
                type=T.OBJECT,
                properties=properties or {},
                required=required or [],
            ),
        )

    declarations = [
        declaration(
            "open_feature",
            "Open a SehatSaathi screen for the patient. Use when the patient asks to view or upload something.",
            {"feature": string("Screen to open", ["records", "sharing", "prescriptions", "reminders", "nearby_care"])},
            ["feature"],
        ),
        declaration(
            "list_health_records",
            "Read the patient's own saved health summaries. Never show records belonging to another patient.",
        ),
        declaration(
            "read_health_record",
            "Read one of the patient's own saved health summaries by its numeric ID.",
            {"summary_id": integer("Saved summary ID")}, ["summary_id"],
        ),
        declaration(
            "prepare_save_health_summary",
            "Prepare a health summary from this voice conversation. Read the proposed summary to the patient and ask for clear spoken confirmation before calling confirm_pending_action. Never save directly.",
        ),
        declaration(
            "list_share_permissions",
            "Read the patient's current and past health-record sharing permissions.",
        ),
        declaration(
            "prepare_share_health_record",
            "Prepare to share one selected saved summary with a registered caregiver or doctor. This does not share yet. Read the recipient email, role and summary ID to the patient, then ask for explicit spoken confirmation before confirm_pending_action.",
            {
                "summary_id": integer("Saved summary ID"),
                "recipient_email": string("Registered recipient email address"),
                "recipient_role": string("Recipient account role", ["caregiver", "doctor"]),
            }, ["summary_id", "recipient_email", "recipient_role"],
        ),
        declaration(
            "prepare_revoke_share_access",
            "Prepare to revoke an existing sharing permission. This does not revoke access yet. Confirm with the patient before confirm_pending_action.",
            {"grant_id": integer("Sharing permission ID")}, ["grant_id"],
        ),
        declaration(
            "list_prescriptions",
            "List the patient's uploaded prescriptions and their Gemini AI reading. Explain that AI may misread handwriting and all details need checking against the original.",
        ),
        declaration(
            "read_prescription",
            "Read the Gemini AI interpretation from one of the patient's own uploaded prescriptions by ID. Do not infer unclear medicine names or doses.",
            {"prescription_id": integer("Prescription ID")}, ["prescription_id"],
        ),
        declaration(
            "list_medicine_reminders",
            "Read the patient's active medicine reminders, including only the medicine details the patient confirmed.",
        ),
        declaration(
            "prepare_medicine_reminder",
            "Prepare a reminder using details the patient supplies from their prescription. Repeat medicine name, dose and times, ask the patient to check them against the original prescription and verbally confirm, then call confirm_pending_action. Never recommend or calculate a dose or schedule.",
            {
                "prescription_id": integer("Patient's prescription ID"),
                "medication_name": string("Medicine name exactly as shown on the prescription"),
                "dosage": string("Dose exactly as shown on the prescription; never calculate it"),
                "instructions": string("Instructions copied from the prescription, or Not reported"),
                "times": array_string("Patient-confirmed 24-hour times, e.g. 08:00 and 20:00"),
            }, ["prescription_id", "medication_name", "dosage", "times"],
        ),
        declaration(
            "prepare_cancel_medicine_reminder",
            "Prepare to deactivate one active medicine reminder. Read the medicine and times back and ask for spoken confirmation before confirm_pending_action.",
            {"reminder_id": integer("Reminder ID")}, ["reminder_id"],
        ),
        declaration(
            "find_nearby_care",
            "Find nearby hospitals, clinics and pharmacies using the patient's current location. The browser will ask for location permission; never guess their location.",
            {"radius_m": integer("Search radius in metres, from 500 to 50000")}, [],
        ),
        declaration(
            "confirm_pending_action",
            "Confirm or cancel the one pending save, share, revoke or reminder action. Call only after the patient has just clearly said yes or no after hearing the exact details. Set confirmed true only for a clear yes, false for no. The server independently verifies the latest patient utterance.",
            {"confirmed": boolean("True only when the latest patient utterance is an explicit yes; false for no or cancellation")}, ["confirmed"],
        ),
    ]
    return [types.Tool(function_declarations=declarations)]


def is_explicit_affirmative(text: str) -> bool:
    """Conservative allow-list for a spoken yes on a pending write action."""
    normalized = unicodedata.normalize("NFKC", str(text or "")).casefold().strip()
    normalized = re.sub(r"[\s,!.?।]+", " ", normalized).strip()
    if not normalized:
        return False
    negative = (
        "no", "nope", "not now", "cancel", "stop", "don't", "do not",
        "nahi", "nahin", "mat", "नहीं", "ना", "मत", "रद्द",
    )
    if any(token in normalized for token in negative):
        return False
    affirmative_patterns = (
        r"^(yes|yeah|yep|okay|ok|sure|confirm|go ahead)( please)?( go ahead| do it| save it| share it| proceed)?$",
        r"^(haan|han|ha|ji|theek hai|bilkul)( ji)?( kar do| kar dijiye| share kar do| save kar do| haan kar do)?$",
        r"^(हाँ|हां|जी|ठीक है|बिल्कुल)( जी)?( कर दो| कर दीजिए| शेयर कर दीजिए| सेव कर दीजिए)?$",
        r"^(कर दीजिए|कर दो|शेयर कर दीजिए|सेव कर दीजिए)$",
        r"^(i agree|i confirm|please proceed)$",
    )
    return any(re.fullmatch(pattern, normalized) for pattern in affirmative_patterns)
