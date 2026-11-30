import asyncio
import time

from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base
from app.models import User, HealthSummary, ShareGrant, MedicationReminder, Prescription
from app.crypto import encrypt_json, decrypt_json
from app.security import hash_password
from app.services.voice_tools import is_explicit_affirmative


class FakeSocket:
    def __init__(self):
        self.events = []

    async def send_json(self, data):
        self.events.append(data)


def make_database(monkeypatch):
    import app.main as main

    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    Base.metadata.create_all(engine)
    TestingSession = sessionmaker(bind=engine, autoflush=False, autocommit=False, expire_on_commit=False)
    monkeypatch.setattr(main, "SessionLocal", TestingSession)
    return engine, TestingSession


def create_patient(db):
    patient = User(name="Voice Patient", email="voice-patient@example.com", password_hash=hash_password("test-password-123"), role="patient")
    db.add(patient)
    db.commit()
    db.refresh(patient)
    return patient


def test_explicit_voice_yes_supports_hindi_and_english():
    assert is_explicit_affirmative("हाँ, कर दीजिए")
    assert is_explicit_affirmative("Haan kar do")
    assert is_explicit_affirmative("Yes, please share it")
    assert not is_explicit_affirmative("No, not now")
    assert not is_explicit_affirmative("maybe later")
    assert not is_explicit_affirmative("")


def test_voice_list_records_reads_only_patients_own_records(monkeypatch):
    import app.main as main

    engine, TestingSession = make_database(monkeypatch)
    db = TestingSession()
    patient = create_patient(db)
    db.add(HealthSummary(patient_id=patient.id, payload_encrypted=encrypt_json({
        "symptoms": "headache", "duration": "since yesterday", "severity": "mild", "other_details": "Not reported"
    }), confirmed=True))
    db.commit()
    db.close()

    socket = FakeSocket()
    state = {"patient_turns": [], "last_patient_text": "", "pending_action": None}
    result = asyncio.run(main._execute_voice_tool("list_health_records", {}, patient.id, state, socket, None))
    assert result["ok"] is True
    assert result["count"] == 1
    assert result["records"][0]["symptoms"] == "headache"
    engine.dispose()


def test_voice_save_requires_a_fresh_explicit_patient_yes(monkeypatch):
    import app.main as main

    engine, TestingSession = make_database(monkeypatch)
    db = TestingSession()
    patient = create_patient(db)
    db.close()

    socket = FakeSocket()
    state = {
        "patient_turns": [],
        "last_patient_text": "maybe later",
        "pending_action": {
            "kind": "save_health_summary",
            "payload": {"summary": {"symptoms": "headache", "duration": "Not reported", "severity": "Not reported", "other_details": "Not reported", "summary_text": "Reported concern: headache."}},
            "created_at": time.monotonic(),
        },
    }
    denied = asyncio.run(main._execute_voice_tool("confirm_pending_action", {"confirmed": True}, patient.id, state, socket, None))
    assert denied["ok"] is False
    assert "clear spoken yes" in denied["message"]
    assert state["pending_action"] is not None

    state["last_patient_text"] = "हाँ, कर दीजिए"
    saved = asyncio.run(main._execute_voice_tool("confirm_pending_action", {"confirmed": True}, patient.id, state, socket, None))
    assert saved["ok"] is True and saved["saved"] is True
    assert socket.events[-1]["type"] == "summary_saved"
    db = TestingSession()
    rows = db.scalars(select(HealthSummary).where(HealthSummary.patient_id == patient.id)).all()
    assert len(rows) == 1
    assert decrypt_json(rows[0].payload_encrypted)["symptoms"] == "headache"
    db.close()
    engine.dispose()


def test_voice_share_requires_explicit_confirmation_and_then_creates_grant(monkeypatch):
    import app.main as main

    engine, TestingSession = make_database(monkeypatch)
    db = TestingSession()
    patient = create_patient(db)
    doctor = User(name="Voice Doctor", email="voice-doctor@example.com", password_hash=hash_password("test-password-123"), role="doctor")
    db.add(doctor)
    db.add(HealthSummary(patient_id=patient.id, payload_encrypted=encrypt_json({
        "symptoms": "cough", "duration": "2 days", "severity": "mild", "other_details": "Not reported"
    }), confirmed=True))
    db.commit(); db.refresh(doctor)
    summary = db.scalar(select(HealthSummary).where(HealthSummary.patient_id == patient.id))
    summary_id, doctor_id = summary.id, doctor.id
    db.close()

    socket = FakeSocket()
    state = {"patient_turns": [], "last_patient_text": "Share summary 1 with the doctor", "pending_action": None}
    prepared = asyncio.run(main._execute_voice_tool("prepare_share_health_record", {
        "summary_id": summary_id, "recipient_email": "voice-doctor@example.com", "recipient_role": "doctor"
    }, patient.id, state, socket, None))
    assert prepared["ok"] is True and prepared["needs_confirmation"] is True
    denied = asyncio.run(main._execute_voice_tool("confirm_pending_action", {"confirmed": True}, patient.id, state, socket, None))
    assert denied["ok"] is False

    state["last_patient_text"] = "Yes, please share it"
    saved = asyncio.run(main._execute_voice_tool("confirm_pending_action", {"confirmed": True}, patient.id, state, socket, None))
    assert saved["ok"] is True and saved["shared"] is True
    db = TestingSession()
    grant = db.scalar(select(ShareGrant).where(ShareGrant.patient_id == patient.id))
    assert grant is not None and grant.active is True and grant.grantee_id == doctor_id
    db.close(); engine.dispose()


def test_voice_medicine_reminder_requires_confirmation(monkeypatch):
    import app.main as main

    engine, TestingSession = make_database(monkeypatch)
    db = TestingSession()
    patient = create_patient(db)
    prescription = Prescription(patient_id=patient.id, original_name="prescription.png", stored_path="not-used.enc",
                                extracted_text_encrypted="")
    db.add(prescription); db.commit(); db.refresh(prescription)
    prescription_id = prescription.id
    db.close()

    socket = FakeSocket()
    state = {"patient_turns": [], "last_patient_text": "Create a reminder", "pending_action": None}
    prepared = asyncio.run(main._execute_voice_tool("prepare_medicine_reminder", {
        "prescription_id": prescription_id, "medication_name": "Medicine A", "dosage": "as written",
        "instructions": "Not reported", "times": ["08:00", "20:00"]
    }, patient.id, state, socket, None))
    assert prepared["ok"] is True and prepared["needs_confirmation"] is True

    denied = asyncio.run(main._execute_voice_tool("confirm_pending_action", {"confirmed": True}, patient.id, state, socket, None))
    assert denied["ok"] is False
    db = TestingSession()
    assert db.scalars(select(MedicationReminder).where(MedicationReminder.patient_id == patient.id)).all() == []
    db.close()

    state["last_patient_text"] = "हाँ, कर दीजिए"
    saved = asyncio.run(main._execute_voice_tool("confirm_pending_action", {"confirmed": True}, patient.id, state, socket, None))
    assert saved["ok"] is True and saved["saved"] is True
    db = TestingSession()
    reminder = db.scalar(select(MedicationReminder).where(MedicationReminder.patient_id == patient.id))
    assert reminder is not None and reminder.active
    assert decrypt_json(reminder.medication_encrypted)["times"] == ["08:00", "20:00"]
    db.close(); engine.dispose()


def test_gemini_voice_tool_catalog_covers_read_and_write_features():
    from types import SimpleNamespace
    from app.services.voice_tools import build_voice_tools

    class Schema:
        def __init__(self, **kwargs):
            self.__dict__.update(kwargs)

    class FunctionDeclaration:
        def __init__(self, **kwargs):
            self.__dict__.update(kwargs)

    class Tool:
        def __init__(self, **kwargs):
            self.__dict__.update(kwargs)

    fake_types = SimpleNamespace(
        Schema=Schema,
        Type=SimpleNamespace(STRING="STRING", INTEGER="INTEGER", BOOLEAN="BOOLEAN", ARRAY="ARRAY", OBJECT="OBJECT"),
        FunctionDeclaration=FunctionDeclaration,
        Tool=Tool,
    )
    tools = build_voice_tools(fake_types)
    names = {item.name for item in tools[0].function_declarations}
    assert {
        "list_health_records", "read_health_record", "prepare_save_health_summary",
        "list_share_permissions", "prepare_share_health_record", "prepare_revoke_share_access",
        "list_prescriptions", "read_prescription", "list_medicine_reminders",
        "prepare_medicine_reminder", "prepare_cancel_medicine_reminder",
        "find_nearby_care", "confirm_pending_action", "open_feature",
    } <= names
