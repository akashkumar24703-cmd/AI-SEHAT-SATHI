from __future__ import annotations

import json
import os
import asyncio
import logging
import secrets
import uuid
import time
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from pathlib import Path

from fastapi import FastAPI, Depends, HTTPException, Request, UploadFile, File, Form, WebSocket, WebSocketDisconnect
from fastapi.responses import HTMLResponse, Response, FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy import select, text
from sqlalchemy.orm import Session
from starlette.middleware.sessions import SessionMiddleware

from app.config import APP_NAME, SECRET_KEY, SESSION_HTTPS_ONLY, MAX_UPLOAD_BYTES, UPLOAD_DIR, GEMINI_API_KEY, GEMINI_LIVE_MODEL, GEMINI_TEXT_MODEL, GEMINI_VOICE, GEMINI_API_VERSION
from app.database import Base, engine, get_db, SessionLocal
from app.crypto import encrypt_json, decrypt_json, encrypt_text, decrypt_text, encrypt_bytes, decrypt_bytes
from app.models import User, HealthSummary, ShareGrant, Prescription, MedicationReminder, Conversation
from app.schemas import RegisterIn, LoginIn, LanguageIn, SummaryDraftIn, SummarySaveIn, ShareIn, ReminderIn
from app.security import hash_password, verify_password
from app.services.safety import detect_emergency
from app.services.ai import create_grounded_summary
from app.services.speech import SUPPORTED_LANGUAGES
from app.services.prescription_ai import analyze_prescription, format_prescription_analysis
from app.services.facilities import nearby_facilities
from app.services.voice_tools import build_voice_tools, is_explicit_affirmative

APP_DIR = Path(__file__).resolve().parent
STATIC_DIR = APP_DIR / "static"
TEMPLATES_DIR = APP_DIR / "templates"

@asynccontextmanager
async def lifespan(_app: FastAPI):
    # Convenient for local prototypes. Production deployments should run Alembic migrations.
    if os.getenv("AUTO_CREATE_TABLES", "true").lower() == "true":
        Base.metadata.create_all(bind=engine)
    yield

app = FastAPI(title=APP_NAME, version="1.0.0", description="Voice-first multilingual healthcare communication prototype", lifespan=lifespan)
app.add_middleware(SessionMiddleware, secret_key=SECRET_KEY, same_site="strict", https_only=SESSION_HTTPS_ONLY, max_age=60 * 60 * 12)
app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")
templates = Jinja2Templates(directory=str(TEMPLATES_DIR))


@app.middleware("http")
async def security_headers(request: Request, call_next):
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    response.headers["Permissions-Policy"] = "camera=(), geolocation=(self), microphone=(self)"
    response.headers["Content-Security-Policy"] = "default-src 'self'; img-src 'self' data:; style-src 'self'; script-src 'self' https://static.sketchfab.com; frame-src https://sketchfab.com; connect-src 'self' ws: wss:; media-src 'self' blob:; object-src 'none'; base-uri 'self'; frame-ancestors 'none'"
    if request.url.scheme == "https":
        response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
    return response


def require_csrf(request: Request):
    token = request.headers.get("x-csrf-token", "")
    expected = request.session.get("csrf_token", "")
    if not expected or not secrets.compare_digest(token, expected):
        raise HTTPException(status_code=403, detail="Your session check expired. Refresh the page and try again.")


def get_current_user(request: Request, db: Session = Depends(get_db)) -> User:
    user_id = request.session.get("user_id")
    if not user_id:
        raise HTTPException(status_code=401, detail="Please sign in first.")
    user = db.get(User, int(user_id))
    if not user:
        request.session.clear()
        raise HTTPException(status_code=401, detail="Session expired. Please sign in again.")
    return user


def require_role(user: User, *roles: str):
    if user.role not in roles:
        raise HTTPException(status_code=403, detail="This action is not available for your account role.")


def utc_iso(value):
    return value.isoformat() if value else None


def summary_view(row: HealthSummary) -> dict:
    payload = decrypt_json(row.payload_encrypted)
    return {"id": row.id, "patient_id": row.patient_id, "created_at": utc_iso(row.created_at), "confirmed": row.confirmed, **payload}


def find_accessible_summary(db: Session, summary_id: int, user: User) -> HealthSummary:
    row = db.get(HealthSummary, summary_id)
    if not row:
        raise HTTPException(status_code=404, detail="Health summary not found.")
    if user.role == "patient" and row.patient_id == user.id:
        return row
    grant = db.scalar(select(ShareGrant).where(
        ShareGrant.summary_id == summary_id,
        ShareGrant.patient_id == row.patient_id,
        ShareGrant.grantee_id == user.id,
        ShareGrant.active.is_(True),
    ))
    if grant:
        return row
    raise HTTPException(status_code=403, detail="The patient has not shared this health summary with you, or access was revoked.")


def _voice_pending(state: dict, kind: str, payload: dict) -> dict:
    pending = state.get("pending_action")
    if pending and time.monotonic() - pending.get("created_at", 0) < 180:
        return {"ok": False, "message": "There is already an action waiting for the patient's confirmation. Please finish or cancel it first."}
    state["pending_action"] = {"kind": kind, "payload": payload, "created_at": time.monotonic()}
    return {"ok": True, "needs_confirmation": True, "action": kind}


async def _voice_summary_from_transcript(turns: list[str], gemini_client) -> dict:
    source = "\n".join(str(item).strip()[:3000] for item in turns if str(item).strip())
    if not source:
        raise ValueError("There are no confirmed patient statements to summarize yet.")
    safety = detect_emergency(source)
    if safety.get("emergency"):
        raise ValueError("A possible emergency warning was detected. Please seek immediate medical help; do not prepare a routine summary.")
    prompt = """Extract a compact health communication summary from the patient's confirmed transcript below. Return JSON with exactly these string fields: symptoms, duration, severity, other_details. Each non-empty value MUST be an exact continuous quote copied character-for-character from one patient statement in the transcript. Do not translate, paraphrase, infer, combine different statements, or add medical facts. Use an empty string for any field that was not explicitly reported. This is not a diagnosis.\n\nCONFIRMED PATIENT TRANSCRIPT:\n""" + source
    from google.genai import types
    response = await gemini_client.aio.models.generate_content(
        model=GEMINI_TEXT_MODEL,
        contents=prompt,
        config=types.GenerateContentConfig(response_mime_type="application/json"),
    )
    values = json.loads(response.text or "{}")
    source_folded = " ".join(source.casefold().split())
    fields = {}
    for key in ("symptoms", "duration", "severity", "other_details"):
        candidate = str(values.get(key) or "").strip()[:500]
        candidate_folded = " ".join(candidate.casefold().split())
        fields[key] = candidate if candidate and candidate_folded in source_folded else "Not reported"
    fields["summary_text"] = (
        f"Reported concern: {fields['symptoms']}. Duration: {fields['duration']}. "
        f"Severity: {fields['severity']}. Other details: {fields['other_details']}."
    )
    fields["safety_note"] = "This summary records the patient's own report. It is not a diagnosis."
    return fields


async def _execute_voice_tool(name: str, args: dict, user_id: int, state: dict, websocket: WebSocket, gemini_client) -> dict:
    """Execute a Gemini Live tool as the signed-in patient, with server-side consent gates."""
    if name == "open_feature":
        feature = str(args.get("feature") or "")
        allowed = {"records", "sharing", "prescriptions", "reminders", "nearby_care"}
        if feature not in allowed:
            return {"ok": False, "message": "That screen is not available."}
        await websocket.send_json({"type": "navigate_feature", "feature": feature})
        return {"ok": True, "opened": feature}

    if name == "find_nearby_care":
        radius = int(args.get("radius_m") or 10000)
        radius = max(500, min(50000, radius))
        loop = asyncio.get_running_loop()
        location_future = loop.create_future()
        state["location_future"] = location_future
        await websocket.send_json({"type": "location_required", "message": "Please allow location access in your browser to find nearby care."})
        try:
            coords = await asyncio.wait_for(location_future, timeout=35)
        except asyncio.TimeoutError:
            return {"ok": False, "message": "Location permission timed out. Ask the patient to use the Find nearby facilities button and try again."}
        except Exception as exc:
            return {"ok": False, "message": str(exc) or "Location permission was not granted."}
        finally:
            state["location_future"] = None
        try:
            results = await nearby_facilities(float(coords["latitude"]), float(coords["longitude"]), radius)
        except Exception:
            logging.exception("Voice nearby-care search failed")
            return {"ok": False, "message": "Nearby facility data is temporarily unavailable."}
        result = {"ok": True, "facilities": results[:8], "source": "OpenStreetMap / Overpass", "location_saved": False}
        await websocket.send_json({"type": "feature_data", "feature": "nearby_care", "data": result})
        return result

    db = SessionLocal()
    try:
        user = db.get(User, int(user_id))
        if not user or user.role != "patient":
            return {"ok": False, "message": "Only the patient account can perform these voice actions."}

        if name == "list_health_records":
            rows = db.scalars(select(HealthSummary).where(HealthSummary.patient_id == user.id).order_by(HealthSummary.created_at.desc()).limit(10)).all()
            records = []
            for row in rows:
                data = decrypt_json(row.payload_encrypted)
                records.append({"id": row.id, "created_at": utc_iso(row.created_at), **data})
            return {"ok": True, "records": records, "count": len(records)}

        if name == "read_health_record":
            row = db.get(HealthSummary, int(args.get("summary_id") or 0))
            if not row or row.patient_id != user.id:
                return {"ok": False, "message": "That health record was not found in this patient's account."}
            return {"ok": True, **summary_view(row)}

        if name == "prepare_save_health_summary":
            turns = list(state.get("patient_turns") or [])
            try:
                summary = await _voice_summary_from_transcript(turns, gemini_client)
            except ValueError as exc:
                return {"ok": False, "message": str(exc)}
            pending = _voice_pending(state, "save_health_summary", {"summary": summary})
            if pending.get("ok"):
                await websocket.send_json({"type": "summary_draft_ready", "summary": summary})
                pending["summary"] = summary
                pending["message"] = "Read the draft back to the patient and ask for explicit spoken confirmation before saving."
            return pending

        if name == "list_share_permissions":
            grants = db.scalars(select(ShareGrant).where(ShareGrant.patient_id == user.id).order_by(ShareGrant.created_at.desc())).all()
            shares = []
            for grant in grants:
                recipient = db.get(User, grant.grantee_id)
                shares.append({"id": grant.id, "summary_id": grant.summary_id,
                               "recipient_email": recipient.email if recipient else "Deleted account",
                               "role": grant.grantee_role, "active": grant.active})
            return {"ok": True, "permissions": shares, "count": len(shares)}

        if name == "prepare_share_health_record":
            summary_id = int(args.get("summary_id") or 0)
            email = str(args.get("recipient_email") or "").strip().lower()
            role = str(args.get("recipient_role") or "")
            summary = db.get(HealthSummary, summary_id)
            recipient = db.scalar(select(User).where(User.email == email)) if email else None
            if not summary or summary.patient_id != user.id:
                return {"ok": False, "message": "That saved health summary was not found."}
            if not recipient or recipient.role != role or role not in {"doctor", "caregiver"} or recipient.id == user.id:
                return {"ok": False, "message": "No registered account with that email and selected caregiver or doctor role was found."}
            pending = _voice_pending(state, "share_health_record", {
                "summary_id": summary_id, "recipient_id": recipient.id,
                "recipient_email": recipient.email, "recipient_role": recipient.role,
            })
            if pending.get("ok"):
                pending.update({"summary_id": summary_id, "recipient_email": recipient.email, "recipient_role": recipient.role,
                                "message": "Nothing has been shared yet. Read the recipient and summary details aloud and ask the patient to say yes or no."})
            return pending

        if name == "prepare_revoke_share_access":
            grant_id = int(args.get("grant_id") or 0)
            grant = db.get(ShareGrant, grant_id)
            if not grant or grant.patient_id != user.id or not grant.active:
                return {"ok": False, "message": "That active sharing permission was not found."}
            recipient = db.get(User, grant.grantee_id)
            pending = _voice_pending(state, "revoke_share_access", {"grant_id": grant.id})
            if pending.get("ok"):
                pending.update({"recipient_email": recipient.email if recipient else "Deleted account", "summary_id": grant.summary_id,
                                "message": "Access is still active until the patient explicitly confirms revocation."})
            return pending

        if name == "list_prescriptions":
            rows = db.scalars(select(Prescription).where(Prescription.patient_id == user.id).order_by(Prescription.created_at.desc()).limit(10)).all()
            items = [{"id": row.id, "original_name": row.original_name, "created_at": utc_iso(row.created_at),
                      "ai_analysis_text": decrypt_text(row.extracted_text_encrypted)[:2500]} for row in rows]
            return {"ok": True, "prescriptions": items, "count": len(items),
                    "notice": "Gemini AI reading is not verified medical instruction. Ask the patient to compare every field with the original prescription and clarify uncertain details with a qualified professional."}

        if name == "read_prescription":
            row = db.get(Prescription, int(args.get("prescription_id") or 0))
            if not row or row.patient_id != user.id:
                return {"ok": False, "message": "That prescription was not found in this patient's account."}
            return {"ok": True, "id": row.id, "original_name": row.original_name,
                    "ai_analysis_text": decrypt_text(row.extracted_text_encrypted)[:5000],
                    "notice": "This is an AI reading aid, not verified medical instruction. Check every medicine name, dose and timing against the original prescription."}

        if name == "list_medicine_reminders":
            rows = db.scalars(select(MedicationReminder).where(MedicationReminder.patient_id == user.id, MedicationReminder.active.is_(True)).order_by(MedicationReminder.created_at.desc()).limit(30)).all()
            reminders = [{"id": row.id, "active": row.active, **decrypt_json(row.medication_encrypted)} for row in rows]
            return {"ok": True, "reminders": reminders, "count": len(reminders)}

        if name == "prepare_medicine_reminder":
            prescription_id = int(args.get("prescription_id") or 0)
            prescription = db.get(Prescription, prescription_id)
            if not prescription or prescription.patient_id != user.id:
                return {"ok": False, "message": "That prescription was not found."}
            medicine = str(args.get("medication_name") or "").strip()[:160]
            dosage = str(args.get("dosage") or "").strip()[:160]
            instructions = str(args.get("instructions") or "Not reported").strip()[:500]
            times = args.get("times") or []
            if not medicine or not dosage or not isinstance(times, list) or not times or len(times) > 6:
                return {"ok": False, "message": "Medicine name, exact dose and at least one reminder time are required. Ask the patient; do not guess."}
            clean_times = []
            for value in times:
                value = str(value).strip()
                try:
                    datetime.strptime(value, "%H:%M")
                except ValueError:
                    return {"ok": False, "message": "Reminder times must use 24-hour HH:MM format."}
                clean_times.append(value)
            payload = {"prescription_id": prescription_id, "medication_name": medicine, "dosage": dosage,
                       "instructions": instructions or "Not reported", "times": clean_times}
            pending = _voice_pending(state, "create_medicine_reminder", payload)
            if pending.get("ok"):
                pending.update({"reminder_details": payload, "message": "The reminder is not saved yet. Ask the patient to verify these details against the original prescription and explicitly confirm."})
            return pending

        if name == "prepare_cancel_medicine_reminder":
            reminder = db.get(MedicationReminder, int(args.get("reminder_id") or 0))
            if not reminder or reminder.patient_id != user.id or not reminder.active:
                return {"ok": False, "message": "That active reminder was not found."}
            details = decrypt_json(reminder.medication_encrypted)
            pending = _voice_pending(state, "cancel_medicine_reminder", {"reminder_id": reminder.id})
            if pending.get("ok"):
                pending.update({"reminder": {"id": reminder.id, **details}, "message": "The reminder remains active until the patient confirms cancellation."})
            return pending

        if name == "confirm_pending_action":
            pending = state.get("pending_action")
            if not pending or time.monotonic() - pending.get("created_at", 0) >= 180:
                state["pending_action"] = None
                return {"ok": False, "message": "There is no active pending action. Prepare the action again."}
            confirmed = args.get("confirmed") is True
            latest_text = str(state.get("last_patient_text") or "")
            if confirmed and not is_explicit_affirmative(latest_text):
                return {"ok": False, "message": "The latest patient statement was not a clear spoken yes. Do not make this change. Ask the patient to say a clear yes or no."}
            if not confirmed:
                state["pending_action"] = None
                return {"ok": True, "cancelled": True, "message": "The patient did not confirm. Nothing was changed."}

            kind, data = pending["kind"], pending["payload"]
            if kind == "save_health_summary":
                row = HealthSummary(patient_id=user.id, payload_encrypted=encrypt_json(data["summary"]), confirmed=True)
                db.add(row)
                db.commit(); db.refresh(row)
                result = {"ok": True, "saved": True, "summary_id": row.id, "summary": summary_view(row)}
                await websocket.send_json({"type": "summary_saved", "summary": result["summary"]})
            elif kind == "share_health_record":
                summary = db.get(HealthSummary, data["summary_id"])
                recipient = db.get(User, data["recipient_id"])
                if not summary or summary.patient_id != user.id or not recipient or recipient.role != data["recipient_role"]:
                    state["pending_action"] = None
                    return {"ok": False, "message": "The record or recipient is no longer available. Nothing was shared."}
                existing = db.scalar(select(ShareGrant).where(ShareGrant.summary_id == summary.id, ShareGrant.grantee_id == recipient.id))
                if existing and existing.active:
                    state["pending_action"] = None
                    return {"ok": False, "message": "This summary is already shared with that account."}
                if existing:
                    existing.active = True; existing.revoked_at = None
                    existing.consent_text = "Patient explicitly confirmed sharing by voice in SehatSaathi AI."
                    grant = existing
                else:
                    grant = ShareGrant(summary_id=summary.id, patient_id=user.id, grantee_id=recipient.id,
                                       grantee_role=recipient.role, active=True,
                                       consent_text="Patient explicitly confirmed sharing by voice in SehatSaathi AI.")
                    db.add(grant)
                db.commit(); db.refresh(grant)
                result = {"ok": True, "shared": True, "permission_id": grant.id,
                          "summary_id": summary.id, "recipient_email": recipient.email, "role": recipient.role}
                await websocket.send_json({"type": "feature_refresh", "feature": "sharing"})
            elif kind == "revoke_share_access":
                grant = db.get(ShareGrant, data["grant_id"])
                if not grant or grant.patient_id != user.id or not grant.active:
                    state["pending_action"] = None
                    return {"ok": False, "message": "That sharing permission is no longer active."}
                grant.active = False; grant.revoked_at = datetime.now(timezone.utc)
                db.commit()
                result = {"ok": True, "revoked": True, "permission_id": grant.id}
                await websocket.send_json({"type": "feature_refresh", "feature": "sharing"})
            elif kind == "create_medicine_reminder":
                prescription = db.get(Prescription, data["prescription_id"])
                if not prescription or prescription.patient_id != user.id:
                    state["pending_action"] = None
                    return {"ok": False, "message": "The prescription is no longer available."}
                details = {key: data[key] for key in ("medication_name", "dosage", "instructions", "times")}
                row = MedicationReminder(patient_id=user.id, prescription_id=prescription.id,
                                         medication_encrypted=encrypt_json(details), active=True)
                db.add(row); db.commit(); db.refresh(row)
                result = {"ok": True, "saved": True, "reminder_id": row.id, **details}
                await websocket.send_json({"type": "feature_refresh", "feature": "reminders"})
            elif kind == "cancel_medicine_reminder":
                reminder = db.get(MedicationReminder, data["reminder_id"])
                if not reminder or reminder.patient_id != user.id or not reminder.active:
                    state["pending_action"] = None
                    return {"ok": False, "message": "That reminder is no longer active."}
                reminder.active = False; db.commit()
                result = {"ok": True, "cancelled": True, "reminder_id": reminder.id}
                await websocket.send_json({"type": "feature_refresh", "feature": "reminders"})
            else:
                state["pending_action"] = None
                return {"ok": False, "message": "This pending action is not supported."}
            state["pending_action"] = None
            return result

        return {"ok": False, "message": f"Unknown voice tool: {name}."}
    finally:
        db.close()


@app.get("/", response_class=HTMLResponse)
def home(request: Request):
    return templates.TemplateResponse(request=request, name="index.html", context={"app_name": APP_NAME})


@app.get("/manifest.webmanifest")
def manifest():
    return FileResponse(STATIC_DIR / "manifest.webmanifest", media_type="application/manifest+json")


@app.get("/sw.js")
def service_worker():
    return FileResponse(STATIC_DIR / "sw.js", media_type="application/javascript", headers={"Service-Worker-Allowed": "/", "Cache-Control": "no-cache"})


@app.get("/api/csrf")
def csrf_token(request: Request):
    token = request.session.get("csrf_token")
    if not token:
        token = secrets.token_urlsafe(32)
        request.session["csrf_token"] = token
    return {"csrf_token": token}


@app.get("/api/health")
def health(db: Session = Depends(get_db)):
    db.execute(text("SELECT 1"))
    return {"status": "ok", "database": "connected", "app": APP_NAME}


@app.get("/api/languages")
def languages():
    return {"languages": SUPPORTED_LANGUAGES}


@app.websocket("/ws/gemini")
async def gemini_voice_agent(websocket: WebSocket):
    """Server-side Gemini Live bridge. The Gemini API key never leaves FastAPI."""
    await websocket.accept()
    session_data = websocket.scope.get("session") or {}
    user_id = session_data.get("user_id")
    if not user_id:
        await websocket.send_json({"type": "error", "message": "Please sign in before starting the voice agent."})
        await websocket.close(code=1008)
        return

    try:
        auth = await asyncio.wait_for(websocket.receive_json(), timeout=10)
    except Exception:
        await websocket.close(code=1008)
        return

    expected_csrf = session_data.get("csrf_token", "")
    received_csrf = str(auth.get("csrf_token", "")) if isinstance(auth, dict) else ""
    if not expected_csrf or not secrets.compare_digest(received_csrf, expected_csrf):
        await websocket.send_json({"type": "error", "message": "Session check failed. Refresh the page and try again."})
        await websocket.close(code=1008)
        return
    if auth.get("provider_consent") is not True:
        await websocket.send_json({"type": "error", "message": "Please give consent before using Gemini voice services."})
        await websocket.close(code=1008)
        return

    db = SessionLocal()
    try:
        user = db.get(User, int(user_id))
        if not user or user.role != "patient":
            await websocket.send_json({"type": "error", "message": "Only patient accounts can start a voice health conversation."})
            await websocket.close(code=1008)
            return
    finally:
        db.close()

    if not GEMINI_API_KEY:
        await websocket.send_json({"type": "error", "message": "Gemini is not configured. Add GEMINI_API_KEY to your server .env file."})
        await websocket.close(code=1011)
        return

    language = str(auth.get("language") or "hi-IN")
    language_names = {
        "hi-IN": "simple Hindi (India)",
        "en-IN": "simple Indian English",
        "hinglish": "natural Hinglish, mixing Hindi and English",
        "bho-IN": "simple Bhojpuri-influenced Hindi where natural; do not exaggerate dialect",
    }
    language_name = language_names.get(language, "the language the patient naturally uses")
    instructions = f"""You are SehatSaathi AI, a respectful voice-first health communication assistant for rural communities, elderly people and first-time smartphone users in India.

LANGUAGE: Start in {language_name}. Understand Hindi, English, Hinglish and Bhojpuri-influenced Hindi. Follow the patient's preferred language and switch whenever they ask. Use simple spoken words, short sentences, a calm pace and one question at a time. If the transcript is unclear, ask the patient to repeat it; do not guess.

CONVERSATION: Help the patient explain their own concern naturally. Ask one follow-up at a time about symptoms, when they began, severity in the patient's own words, and any other detail they want to share. Do not ask again for information already supplied. Keep the conversation easy and warm. When the patient asks for a summary, tell them you will prepare a reviewable summary and never claim it has been saved.

MEDICAL SAFETY: You are not a doctor. Never diagnose, suggest a disease, prescribe or recommend changing medication, or provide treatment instructions. Do not infer age, gender, history, medication, symptoms, duration or severity. A server-side emergency phrase check runs before every confirmed patient message is forwarded to you. If the conversation mentions a potentially serious emergency, advise immediate in-person medical help and India's emergency numbers 112 / 108. Do not continue routine questioning.

PRIVACY AND APP ACTIONS: You have server-side tools for the signed-in patient's own health records, sharing permissions, prescriptions, reminders and nearby care. Use those tools whenever the patient asks to read, list, find, save, share, revoke or manage these items. Never make up records or claim an action succeeded unless the tool result says it succeeded. A patient may read only their own records. Never expose another patient's private records.

WRITE SAFETY: Any write action is a two-step process. First call the matching prepare_* tool. Read the exact record, recipient email/role, medicine name, dose and time details back to the patient and ask for explicit spoken yes/no. Only after the next patient turn is clearly affirmative may you call confirm_pending_action with confirmed=true. If they say no, call it with false. Never confirm from your own statement, a previous turn, silence or ambiguity. The server independently checks the latest patient utterance. Never invent or calculate medicine doses or schedules; reminders must be checked by the patient against their original prescription. AI document reading can be wrong. Sharing requires explicit patient consent and a registered recipient. Never save, share, revoke or create/cancel reminders without this confirmation.

HEALTH RECORDS: Use list_health_records/read_health_record to read saved records. Use prepare_save_health_summary to prepare a summary only from confirmed statements in this conversation; read it back and ask permission before saving. Use prepare_share_health_record or prepare_revoke_share_access for sharing changes. Use list_share_permissions to report permissions.

PRESCRIPTIONS AND REMINDERS: Use list_prescriptions/read_prescription to read the Gemini AI interpretation of uploaded prescriptions. Clearly warn that AI may misread handwriting or details; never guess anything marked unclear. If no prescription exists, use open_feature with prescriptions and ask the patient to select/upload the original image or PDF. Use list_medicine_reminders to read reminders. Use prepare_medicine_reminder and prepare_cancel_medicine_reminder for changes, always with the explicit confirmation procedure.

NEARBY CARE: Use find_nearby_care when asked for nearby hospitals, clinics or pharmacies. The browser will request location permission. Never infer the user's location. Clearly state that map data may be incomplete and recommend calling the facility to confirm availability.

ANATOMY EDUCATION: The patient may click a structure in the interactive 3D anatomy model or select a labeled body-part shortcut. Explain only general, age-appropriate human anatomy in the patient's chosen language: what the structure is, where it is generally located, its main normal function, and one simple fact. Do not diagnose, infer symptoms, recommend treatment, or imply the selected structure is causing a problem. If the clicked model label is unclear or generic, do not guess; say it could not be identified from the model label and ask the patient to choose a labeled body-part shortcut or say the part's name. Keep the explanation clear and suitable for a general audience.

VOICE TURN-TAKING: Every confirmed patient message must receive a useful response. If a tool returns an error, explain it in simple words and ask a focused follow-up. Do not go silent. When no tool is needed, answer conversationally in a few sentences and ask at most one follow-up question.

VOICE: Speak naturally and briefly. Begin by saying exactly: 'Namaste! Main SehatSaathi AI hoon. Aap batayein, aapko kya pareshani ho rahi hai?'"""

    try:
        from google import genai
        from google.genai import types
    except ImportError:
        await websocket.send_json({"type": "error", "message": "Gemini SDK missing. Run: python -m pip install -r requirements.txt"})
        await websocket.close(code=1011)
        return

    client = genai.Client(api_key=GEMINI_API_KEY, http_options=types.HttpOptions(api_version=GEMINI_API_VERSION))
    live_config = types.LiveConnectConfig(
        response_modalities=["AUDIO"],
        speech_config=types.SpeechConfig(
            voice_config=types.VoiceConfig(
                prebuilt_voice_config=types.PrebuiltVoiceConfig(voice_name=GEMINI_VOICE)
            )
        ),
        output_audio_transcription=types.AudioTranscriptionConfig(),
        system_instruction=types.Content(parts=[types.Part(text=instructions)]),
        tools=build_voice_tools(types),
    )

    from app.services.gemini_live import relay_gemini_responses


    try:
        async with client.aio.live.connect(model=GEMINI_LIVE_MODEL, config=live_config) as gemini_session:
            await websocket.send_json({"type": "ready", "provider": "Gemini Live", "model": GEMINI_LIVE_MODEL})
            await gemini_session.send_client_content(
                turns=types.Content(role="user", parts=[types.Part(text="Start the conversation now. Greet the patient using the exact opening line in your instructions, then ask them to describe what is troubling them. Ask only one question and wait." )]),
                turn_complete=True,
            )
            voice_state = {"patient_turns": [], "last_patient_text": "", "pending_action": None, "location_future": None}

            async def on_tool_call(tool_name, tool_args):
                return await _execute_voice_tool(
                    tool_name, tool_args, int(user_id), voice_state, websocket, client
                )

            receiver = asyncio.create_task(
                relay_gemini_responses(gemini_session, websocket, on_tool_call=on_tool_call)
            )
            try:
                while True:
                    message = await websocket.receive_json()
                    if not isinstance(message, dict):
                        continue
                    message_type = message.get("type")
                    if message_type == "end":
                        break
                    if message_type == "location":
                        future = voice_state.get("location_future")
                        if future and not future.done():
                            try:
                                latitude = float(message.get("latitude"))
                                longitude = float(message.get("longitude"))
                                if not (-90 <= latitude <= 90 and -180 <= longitude <= 180):
                                    raise ValueError("Location coordinates are invalid.")
                                future.set_result({"latitude": latitude, "longitude": longitude})
                            except Exception:
                                future.set_exception(ValueError("Browser returned invalid location coordinates."))
                        continue
                    if message_type == "location_error":
                        future = voice_state.get("location_future")
                        if future and not future.done():
                            future.set_exception(ValueError(str(message.get("message") or "Location permission was not granted.")))
                        continue
                    if message_type != "message":
                        continue
                    patient_text = str(message.get("text") or "").strip()[:3000]
                    if not patient_text:
                        await websocket.send_json({"type": "message_error", "message": "I did not receive any words. Please speak again."})
                        continue

                    # Critical: the server checks emergency phrases before sending any patient text to Gemini.
                    safety = detect_emergency(patient_text)
                    if safety.get("emergency"):
                        await websocket.send_json({"type": "emergency", "triage": safety})
                        break

                    voice_state["last_patient_text"] = patient_text
                    voice_state["patient_turns"].append(patient_text)
                    voice_state["patient_turns"] = voice_state["patient_turns"][-50:]
                    try:
                        await gemini_session.send_client_content(
                            turns=types.Content(role="user", parts=[types.Part(text=patient_text)]),
                            turn_complete=True,
                        )
                        await websocket.send_json({"type": "message_received"})
                    except Exception:
                        logging.exception("Could not forward patient transcript to Gemini Live")
                        await websocket.send_json({"type": "message_error", "message": "Your words reached SehatSaathi, but Gemini could not process them. Please try once more."})
            finally:
                receiver.cancel()
                try:
                    await receiver
                except (asyncio.CancelledError, WebSocketDisconnect):
                    pass
    except WebSocketDisconnect:
        pass
    except Exception:
        logging.exception("Gemini Live session failed")
        try:
            await websocket.send_json({"type": "error", "message": "Gemini could not complete the voice session. Check the API key, Live model access, internet connection and API limits."})
        except Exception:
            pass
    finally:
        try:
            await client.aio.aclose()
        except Exception:
            pass
        try:
            await websocket.close()
        except Exception:
            pass


@app.post("/api/gemini/summary-draft")
async def gemini_summary_draft(payload: dict, user: User = Depends(get_current_user), _csrf=Depends(require_csrf)):
    """Ask Gemini to extract exact user-provided phrases, then verify every field server-side."""
    require_role(user, "patient")
    if payload.get("provider_consent") is not True:
        raise HTTPException(status_code=403, detail="Please agree before sending the transcript to Gemini.")
    if not GEMINI_API_KEY:
        raise HTTPException(status_code=503, detail="Gemini is not configured. Add GEMINI_API_KEY to your server .env file.")
    reported = payload.get("reported_text", [])
    if not isinstance(reported, list):
        raise HTTPException(status_code=422, detail="Transcript must be a list of spoken turns.")
    turns = [str(item).strip()[:3000] for item in reported[:50] if str(item).strip()]
    source = "\n".join(turns)
    if not source:
        raise HTTPException(status_code=400, detail="There are no confirmed patient statements to summarize yet.")
    safety = detect_emergency(source)
    if safety.get("emergency"):
        return {"triage": safety, "summary": None}

    prompt = """Extract a compact health communication summary from the patient's confirmed transcript below. Return JSON with exactly these string fields: symptoms, duration, severity, other_details. Each non-empty value MUST be an exact continuous quote copied character-for-character from one patient statement in the transcript. Do not translate, paraphrase, infer, combine different statements, or add medical facts. Use an empty string for any field that was not explicitly reported. The summary is not a diagnosis.

CONFIRMED PATIENT TRANSCRIPT:
""" + source
    try:
        from google import genai
        from google.genai import types
        client = genai.Client(api_key=GEMINI_API_KEY, http_options=types.HttpOptions(api_version=GEMINI_API_VERSION))
        try:
            response = await client.aio.models.generate_content(
                model=GEMINI_TEXT_MODEL,
                contents=prompt,
                config=types.GenerateContentConfig(response_mime_type="application/json"),
            )
            raw = response.text or "{}"
        finally:
            await client.aio.aclose()
        values = json.loads(raw)
    except ImportError:
        raise HTTPException(status_code=503, detail="Gemini SDK missing. Run: python -m pip install -r requirements.txt")
    except Exception:
        logging.exception("Gemini summary extraction failed")
        raise HTTPException(status_code=502, detail="Gemini could not prepare the summary. Please try again.")

    source_folded = " ".join(source.casefold().split())
    fields = {}
    for key in ("symptoms", "duration", "severity", "other_details"):
        candidate = str(values.get(key) or "").strip()[:500]
        candidate_folded = " ".join(candidate.casefold().split())
        fields[key] = candidate if candidate and candidate_folded in source_folded else "Not reported"
    fields["summary_text"] = (
        f"Reported concern: {fields['symptoms']}. Duration: {fields['duration']}. "
        f"Severity: {fields['severity']}. Other details: {fields['other_details']}."
    )
    fields["ai_used"] = True
    fields["safety_note"] = "Gemini extracted exact patient-provided phrases; each field was checked against the confirmed transcript. This is not a diagnosis."
    return {"triage": safety, "summary": fields}


@app.post("/api/voice/summary-draft")
def voice_summary_draft(payload: dict, user: User = Depends(get_current_user), _csrf=Depends(require_csrf)):
    """Accept only verbatim field excerpts from the user's own visible transcript."""
    require_role(user, "patient")
    reported = payload.get("reported_text", [])
    if not isinstance(reported, list):
        raise HTTPException(status_code=422, detail="Transcript must be a list of spoken turns.")
    source = " ".join(str(item)[:3000] for item in reported[:50])
    source_folded = " ".join(source.casefold().split())
    fields = {}
    for key in ("symptoms", "duration", "severity", "other_details"):
        candidate = str(payload.get(key) or "").strip()[:500]
        candidate_folded = " ".join(candidate.casefold().split())
        # Prevent invented/paraphrased data: only accept an exact phrase present in transcript.
        fields[key] = candidate if candidate and candidate_folded in source_folded else "Not reported"
    safety = detect_emergency(source)
    if safety.get("emergency"):
        return {"triage": safety, "summary": None}
    fields["summary_text"] = (
        f"Reported concern: {fields['symptoms']}. Duration: {fields['duration']}. "
        f"Severity: {fields['severity']}. Other details: {fields['other_details']}."
    )
    fields["ai_used"] = False
    fields["safety_note"] = "Only exact excerpts of the patient's own spoken words are included. This is not a diagnosis."
    return {"triage": safety, "summary": fields}


@app.post("/api/register", status_code=201)
def register(payload: RegisterIn, request: Request, db: Session = Depends(get_db)):
    email = payload.email.lower().strip()
    if db.scalar(select(User).where(User.email == email)):
        raise HTTPException(status_code=409, detail="An account with this email already exists.")
    if payload.language not in SUPPORTED_LANGUAGES:
        raise HTTPException(status_code=422, detail="Unsupported language selection.")
    user = User(name=payload.name.strip(), email=email, password_hash=hash_password(payload.password), role=payload.role, language=payload.language)
    db.add(user)
    db.commit()
    db.refresh(user)
    request.session.clear()
    request.session["user_id"] = user.id
    request.session["csrf_token"] = secrets.token_urlsafe(32)
    return {"id": user.id, "name": user.name, "email": user.email, "role": user.role, "language": user.language}


@app.post("/api/login")
def login(payload: LoginIn, request: Request, db: Session = Depends(get_db)):
    user = db.scalar(select(User).where(User.email == payload.email.lower().strip()))
    if not user or not verify_password(payload.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Email or password is incorrect.")
    request.session.clear()
    request.session["user_id"] = user.id
    request.session["csrf_token"] = secrets.token_urlsafe(32)
    return {"id": user.id, "name": user.name, "email": user.email, "role": user.role, "language": user.language}


@app.post("/api/logout")
def logout(request: Request, _csrf=Depends(require_csrf)):
    request.session.clear()
    return {"ok": True}


@app.get("/api/me")
def me(user: User = Depends(get_current_user)):
    return {"id": user.id, "name": user.name, "email": user.email, "role": user.role, "language": user.language}


@app.patch("/api/me/language")
def set_language(payload: LanguageIn, db: Session = Depends(get_db), user: User = Depends(get_current_user), _csrf=Depends(require_csrf)):
    if payload.language not in SUPPORTED_LANGUAGES:
        raise HTTPException(status_code=422, detail="Unsupported language selection.")
    user.language = payload.language
    db.commit()
    return {"language": user.language}


@app.post("/api/triage")
def triage(payload: dict, user: User = Depends(get_current_user), _csrf=Depends(require_csrf)):
    text_value = str(payload.get("text", ""))[:5000]
    # Rule-based safety check runs before any AI service is contacted.
    return detect_emergency(text_value)


@app.post("/api/summary/draft")
async def summary_draft(payload: SummaryDraftIn, user: User = Depends(get_current_user), _csrf=Depends(require_csrf)):
    require_role(user, "patient")
    combined = " ".join([payload.symptoms, payload.duration, payload.severity, payload.other_details])
    triage_result = detect_emergency(combined)  # Always before any AI response.
    if triage_result["emergency"]:
        return {"summary": None, "triage": triage_result, "requires_confirmation": False}
    summary = await create_grounded_summary(payload.model_dump(), allow_ai=payload.ai_processing_consent)
    return {"summary": summary, "triage": triage_result, "requires_confirmation": True}


@app.post("/api/summaries", status_code=201)
def save_summary(payload: SummarySaveIn, db: Session = Depends(get_db), user: User = Depends(get_current_user), _csrf=Depends(require_csrf)):
    require_role(user, "patient")
    if not payload.confirmed:
        raise HTTPException(status_code=400, detail="The patient must confirm before saving a health summary.")
    required = ("symptoms", "duration", "severity", "other_details")
    if any(key not in payload.summary for key in required):
        raise HTTPException(status_code=422, detail="The health summary is incomplete.")
    safe_payload = {key: str(payload.summary.get(key) or "Not reported")[:3000] for key in required}
    safe_payload["summary_text"] = str(payload.summary.get("summary_text", ""))[:5000]
    row = HealthSummary(patient_id=user.id, payload_encrypted=encrypt_json(safe_payload), confirmed=True)
    db.add(row)
    db.commit()
    db.refresh(row)
    return summary_view(row)


@app.get("/api/summaries")
def list_summaries(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    if user.role == "patient":
        rows = db.scalars(select(HealthSummary).where(HealthSummary.patient_id == user.id).order_by(HealthSummary.created_at.desc())).all()
    else:
        rows = db.scalars(select(HealthSummary).join(ShareGrant, ShareGrant.summary_id == HealthSummary.id).where(
            ShareGrant.grantee_id == user.id, ShareGrant.active.is_(True)
        ).order_by(HealthSummary.created_at.desc())).all()
    return [summary_view(row) for row in rows]


@app.get("/api/summaries/{summary_id}")
def get_summary(summary_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return summary_view(find_accessible_summary(db, summary_id, user))


@app.delete("/api/summaries/{summary_id}")
def delete_summary(summary_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user), _csrf=Depends(require_csrf)):
    require_role(user, "patient")
    row = db.get(HealthSummary, summary_id)
    if not row or row.patient_id != user.id:
        raise HTTPException(status_code=404, detail="Health summary not found.")
    db.delete(row)
    db.commit()
    return {"deleted": True}


@app.post("/api/summaries/{summary_id}/share", status_code=201)
def share_summary(summary_id: int, payload: ShareIn, db: Session = Depends(get_db), user: User = Depends(get_current_user), _csrf=Depends(require_csrf)):
    require_role(user, "patient")
    if not payload.consent:
        raise HTTPException(status_code=400, detail="Explicit patient consent is required before sharing.")
    summary = db.get(HealthSummary, summary_id)
    if not summary or summary.patient_id != user.id:
        raise HTTPException(status_code=404, detail="Health summary not found.")
    recipient = db.scalar(select(User).where(User.email == payload.recipient_email.lower().strip()))
    if not recipient:
        raise HTTPException(status_code=404, detail="No registered account was found for this email.")
    if recipient.id == user.id or recipient.role != payload.recipient_role:
        raise HTTPException(status_code=400, detail="Choose a registered caregiver or doctor account with the matching role.")
    existing = db.scalar(select(ShareGrant).where(ShareGrant.summary_id == summary_id, ShareGrant.grantee_id == recipient.id))
    if existing and existing.active:
        raise HTTPException(status_code=409, detail="This summary is already shared with that account.")
    if existing:
        existing.active = True
        existing.revoked_at = None
        existing.consent_text = "Patient explicitly re-confirmed sharing in SehatSaathi AI."
        grant = existing
    else:
        grant = ShareGrant(summary_id=summary_id, patient_id=user.id, grantee_id=recipient.id,
                           grantee_role=recipient.role, active=True,
                           consent_text="Patient explicitly confirmed sharing in SehatSaathi AI.")
        db.add(grant)
    db.commit()
    db.refresh(grant)
    return {"id": grant.id, "summary_id": grant.summary_id, "recipient_email": recipient.email, "role": grant.grantee_role, "active": grant.active}


@app.get("/api/shares")
def list_shares(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    if user.role == "patient":
        grants = db.scalars(select(ShareGrant).where(ShareGrant.patient_id == user.id).order_by(ShareGrant.created_at.desc())).all()
        return [{"id": g.id, "summary_id": g.summary_id, "grantee_id": g.grantee_id,
                 "recipient_email": db.get(User, g.grantee_id).email if db.get(User, g.grantee_id) else "Deleted account",
                 "role": g.grantee_role, "active": g.active, "created_at": utc_iso(g.created_at)} for g in grants]
    grants = db.scalars(select(ShareGrant).where(ShareGrant.grantee_id == user.id, ShareGrant.active.is_(True))).all()
    return [{"id": g.id, "summary_id": g.summary_id, "patient_id": g.patient_id, "active": g.active} for g in grants]


@app.delete("/api/shares/{grant_id}")
def revoke_share(grant_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user), _csrf=Depends(require_csrf)):
    require_role(user, "patient")
    grant = db.get(ShareGrant, grant_id)
    if not grant or grant.patient_id != user.id:
        raise HTTPException(status_code=404, detail="Sharing permission not found.")
    grant.active = False
    grant.revoked_at = datetime.now(timezone.utc)
    db.commit()
    return {"revoked": True}


@app.get("/api/conversation")
def get_conversation(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    row = db.scalar(select(Conversation).where(Conversation.user_id == user.id))
    if not row:
        return {"messages": []}
    return {"messages": decrypt_json(row.messages_encrypted).get("messages", [])}


@app.put("/api/conversation")
def save_conversation(payload: dict, db: Session = Depends(get_db), user: User = Depends(get_current_user), _csrf=Depends(require_csrf)):
    messages = payload.get("messages", [])
    if not isinstance(messages, list) or len(messages) > 100:
        raise HTTPException(status_code=422, detail="Conversation history is not valid.")
    clean = []
    for item in messages:
        if not isinstance(item, dict):
            continue
        clean.append({"role": str(item.get("role", "assistant"))[:20], "text": str(item.get("text", ""))[:3000], "time": str(item.get("time", ""))[:50]})
    row = db.scalar(select(Conversation).where(Conversation.user_id == user.id))
    if not row:
        row = Conversation(user_id=user.id, messages_encrypted=encrypt_json({"messages": clean}))
        db.add(row)
    else:
        row.messages_encrypted = encrypt_json({"messages": clean})
    db.commit()
    return {"saved": True, "count": len(clean)}


@app.delete("/api/conversation")
def delete_conversation(db: Session = Depends(get_db), user: User = Depends(get_current_user), _csrf=Depends(require_csrf)):
    row = db.scalar(select(Conversation).where(Conversation.user_id == user.id))
    if row:
        db.delete(row)
        db.commit()
    return {"deleted": True}


@app.post("/api/prescriptions/upload", status_code=201)
async def upload_prescription(
    file: UploadFile = File(...),
    ai_processing_consent: bool = Form(False),
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
    _csrf=Depends(require_csrf),
):
    require_role(user, "patient")
    if not ai_processing_consent:
        raise HTTPException(status_code=403, detail="Please consent before sending this health document to Gemini AI for reading.")
    if not GEMINI_API_KEY:
        raise HTTPException(status_code=503, detail="Gemini is not configured. Add GEMINI_API_KEY to the server .env file.")

    suffix = Path(file.filename or "").suffix.lower()
    mime_types = {".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".webp": "image/webp", ".pdf": "application/pdf"}
    if suffix not in mime_types:
        raise HTTPException(status_code=415, detail="Upload a PNG, JPG, WEBP or PDF prescription.")
    content = await file.read(MAX_UPLOAD_BYTES + 1)
    if not content or len(content) > MAX_UPLOAD_BYTES:
        raise HTTPException(status_code=413, detail="The file is empty or larger than the upload limit.")
    if suffix == ".pdf" and not content.startswith(b"%PDF"):
        raise HTTPException(status_code=415, detail="The uploaded PDF file could not be verified.")
    if suffix == ".png" and not content.startswith(b"\x89PNG\r\n\x1a\n"):
        raise HTTPException(status_code=415, detail="The uploaded PNG file could not be verified.")
    if suffix in (".jpg", ".jpeg") and not content.startswith(b"\xff\xd8\xff"):
        raise HTTPException(status_code=415, detail="The uploaded JPEG file could not be verified.")
    if suffix == ".webp" and not (content.startswith(b"RIFF") and content[8:12] == b"WEBP"):
        raise HTTPException(status_code=415, detail="The uploaded WEBP file could not be verified.")

    try:
        analysis = await analyze_prescription(content, mime_types[suffix])
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc))
    except Exception:
        logging.exception("Gemini prescription analysis failed")
        raise HTTPException(status_code=502, detail="Gemini could not read this prescription. Try a clearer photo or PDF.")

    analysis_text = format_prescription_analysis(analysis)
    stored_name = f"{uuid.uuid4().hex}.enc"
    path = UPLOAD_DIR / stored_name
    path.write_bytes(encrypt_bytes(content))
    row = Prescription(
        patient_id=user.id,
        original_name=(file.filename or "prescription")[:255],
        stored_path=str(path),
        extracted_text_encrypted=encrypt_text(analysis_text),
    )
    db.add(row)
    db.commit()
    db.refresh(row)
    return {
        "id": row.id,
        "original_name": row.original_name,
        "ai_analysis": analysis,
        "ai_analysis_text": analysis_text,
        "ai_provider": "Gemini",
        "needs_manual_review": True,
        "notice": "Gemini AI has prepared a reading aid, not verified medical instructions. Compare every medicine name, dose and timing with the original prescription. Ask a qualified professional about anything unclear before creating a reminder.",
    }


@app.get("/api/prescriptions")
def list_prescriptions(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    require_role(user, "patient")
    rows = db.scalars(select(Prescription).where(Prescription.patient_id == user.id).order_by(Prescription.created_at.desc())).all()
    return [{"id": r.id, "original_name": r.original_name, "created_at": utc_iso(r.created_at),
             "ai_analysis_text": decrypt_text(r.extracted_text_encrypted)} for r in rows]


@app.get("/api/prescriptions/{prescription_id}/file")
def download_prescription(prescription_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    require_role(user, "patient")
    row = db.get(Prescription, prescription_id)
    if not row or row.patient_id != user.id:
        raise HTTPException(status_code=404, detail="Prescription not found.")
    try:
        content = decrypt_bytes(Path(row.stored_path).read_bytes())
    except Exception:
        raise HTTPException(status_code=410, detail="The encrypted prescription file is unavailable.")
    suffix = Path(row.original_name).suffix.lower()
    mime = "application/pdf" if suffix == ".pdf" else "image/jpeg" if suffix in (".jpg", ".jpeg") else "image/png" if suffix == ".png" else "image/webp"
    safe_name = Path(row.original_name).name.replace('"', "")
    return Response(content=content, media_type=mime, headers={"Content-Disposition": f'attachment; filename="{safe_name}"', "Cache-Control": "no-store"})


@app.delete("/api/prescriptions/{prescription_id}")
def delete_prescription(prescription_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user), _csrf=Depends(require_csrf)):
    require_role(user, "patient")
    row = db.get(Prescription, prescription_id)
    if not row or row.patient_id != user.id:
        raise HTTPException(status_code=404, detail="Prescription not found.")
    reminders = db.scalars(select(MedicationReminder).where(MedicationReminder.prescription_id == prescription_id)).all()
    for reminder in reminders:
        db.delete(reminder)
    Path(row.stored_path).unlink(missing_ok=True)
    db.delete(row)
    db.commit()
    return {"deleted": True}


@app.post("/api/reminders", status_code=201)
def create_reminder(payload: ReminderIn, db: Session = Depends(get_db), user: User = Depends(get_current_user), _csrf=Depends(require_csrf)):
    require_role(user, "patient")
    if not payload.confirmed_from_prescription:
        raise HTTPException(status_code=400, detail="Confirm the medicine details against the prescription before setting a reminder.")
    prescription = db.get(Prescription, payload.prescription_id)
    if not prescription or prescription.patient_id != user.id:
        raise HTTPException(status_code=404, detail="Prescription not found.")
    valid_times = []
    for value in payload.times:
        try:
            datetime.strptime(value, "%H:%M")
            valid_times.append(value)
        except ValueError:
            raise HTTPException(status_code=422, detail="Reminder times must use 24-hour HH:MM format.")
    details = {"medication_name": payload.medication_name.strip(), "dosage": payload.dosage.strip(),
               "instructions": payload.instructions.strip() or "Not reported", "times": valid_times}
    row = MedicationReminder(patient_id=user.id, prescription_id=prescription.id, medication_encrypted=encrypt_json(details))
    db.add(row)
    db.commit()
    db.refresh(row)
    return {"id": row.id, "active": row.active, **details}


@app.get("/api/reminders")
def get_reminders(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    require_role(user, "patient")
    rows = db.scalars(select(MedicationReminder).where(MedicationReminder.patient_id == user.id, MedicationReminder.active.is_(True)).order_by(MedicationReminder.created_at.desc())).all()
    return [{"id": r.id, "active": r.active, **decrypt_json(r.medication_encrypted)} for r in rows]


@app.delete("/api/reminders/{reminder_id}")
def delete_reminder(reminder_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user), _csrf=Depends(require_csrf)):
    require_role(user, "patient")
    row = db.get(MedicationReminder, reminder_id)
    if not row or row.patient_id != user.id:
        raise HTTPException(status_code=404, detail="Reminder not found.")
    row.active = False
    db.commit()
    return {"deleted": True}


@app.get("/api/facilities")
async def facilities(latitude: float, longitude: float, radius_m: int = 10000, user: User = Depends(get_current_user)):
    if not (-90 <= latitude <= 90 and -180 <= longitude <= 180):
        raise HTTPException(status_code=422, detail="Location coordinates are not valid.")
    if not 500 <= radius_m <= 50000:
        raise HTTPException(status_code=422, detail="Search radius must be between 500 m and 50 km.")
    try:
        items = await nearby_facilities(latitude, longitude, radius_m)
        return {"facilities": items, "source": "OpenStreetMap / Overpass", "location_saved": False}
    except Exception:
        raise HTTPException(status_code=503, detail="Nearby facility data is temporarily unavailable. Please try again later.")


@app.delete("/api/account")
def delete_account(request: Request, db: Session = Depends(get_db), user: User = Depends(get_current_user), _csrf=Depends(require_csrf)):
    # Explicit self-service deletion: remove records, sharing grants, conversations, and encrypted uploads.
    grants = db.scalars(select(ShareGrant).where((ShareGrant.patient_id == user.id) | (ShareGrant.grantee_id == user.id))).all()
    for grant in grants:
        db.delete(grant)
    prescriptions = db.scalars(select(Prescription).where(Prescription.patient_id == user.id)).all()
    for item in prescriptions:
        try:
            Path(item.stored_path).unlink(missing_ok=True)
        except Exception:
            pass
        db.delete(item)
    reminders = db.scalars(select(MedicationReminder).where(MedicationReminder.patient_id == user.id)).all()
    for item in reminders:
        db.delete(item)
    summaries = db.scalars(select(HealthSummary).where(HealthSummary.patient_id == user.id)).all()
    for item in summaries:
        db.delete(item)
    conversation = db.scalar(select(Conversation).where(Conversation.user_id == user.id))
    if conversation:
        db.delete(conversation)
    db.delete(user)
    db.commit()
    request.session.clear()
    return {"deleted": True}
