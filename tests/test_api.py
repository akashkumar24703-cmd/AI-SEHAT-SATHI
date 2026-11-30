import pytest
from fastapi.testclient import TestClient
from app.main import app


def auth_headers(client):
    return {"X-CSRF-Token": client.get("/api/csrf").json()["csrf_token"]}


def test_health_and_language_endpoints(client):
    assert client.get("/api/health").json()["status"] == "ok"
    languages = client.get("/api/languages").json()["languages"]
    assert {"hi-IN", "en-IN", "hinglish", "bho-IN"}.issubset(languages.keys())


def test_health_summary_requires_patient_confirmation(client, register_user):
    _, headers = register_user(client, "Patient One", "patient-one@example.com", "patient")
    summary = {
        "symptoms": "Mujhe headache aur body pain ho raha hai",
        "duration": "Since yesterday",
        "severity": "Mild",
        "other_details": "Not reported",
        "summary_text": "Reported concern: Mujhe headache aur body pain ho raha hai.",
    }
    rejected = client.post("/api/summaries", json={"summary": summary, "confirmed": False}, headers=headers)
    assert rejected.status_code == 400
    saved = client.post("/api/summaries", json={"summary": summary, "confirmed": True}, headers=headers)
    assert saved.status_code == 201
    assert saved.json()["symptoms"] == summary["symptoms"]
    assert saved.json()["severity"] == "Mild"


def test_emergency_stops_before_model_response(monkeypatch, client, register_user):
    _, headers = register_user(client, "Patient Two", "patient-two@example.com", "patient")

    async def should_not_run(_payload):
        raise AssertionError("The summary formatter must not run for emergency warning phrases")

    monkeypatch.setattr("app.main.create_grounded_summary", should_not_run)
    response = client.post("/api/summary/draft", json={
        "symptoms": "I have severe chest pain",
        "duration": "Just now",
        "severity": "Severe",
        "other_details": "Not reported",
        "language": "en-IN",
    }, headers=headers)
    assert response.status_code == 200
    body = response.json()
    assert body["triage"]["emergency"] is True
    assert body["summary"] is None
    assert body["requires_confirmation"] is False


def test_sharing_requires_explicit_consent_and_is_revocable(client, register_user):
    patient, patient_headers = register_user(client, "Patient Three", "patient-three@example.com", "patient")
    summary = client.post("/api/summaries", json={"summary": {
        "symptoms": "headache", "duration": "1 day", "severity": "Mild", "other_details": "Not reported"
    }, "confirmed": True}, headers=patient_headers).json()

    with TestClient(app) as doctor_client:
        doctor_client.post("/api/register", json={"name": "Doctor One", "email": "doctor-one@example.com", "password": "prototype-password-123", "role": "doctor", "language": "hi-IN"})
        no_consent = client.post(f"/api/summaries/{summary['id']}/share", json={
            "recipient_email": "doctor-one@example.com", "recipient_role": "doctor", "consent": False
        }, headers=patient_headers)
        assert no_consent.status_code == 400
        grant = client.post(f"/api/summaries/{summary['id']}/share", json={
            "recipient_email": "doctor-one@example.com", "recipient_role": "doctor", "consent": True
        }, headers=patient_headers)
        assert grant.status_code == 201
        assert len(doctor_client.get("/api/summaries").json()) == 1
        revoke = client.delete(f"/api/shares/{grant.json()['id']}", headers=patient_headers)
        assert revoke.status_code == 200
        assert doctor_client.get("/api/summaries").json() == []


def test_caregiver_cannot_see_an_unshared_patient_record(client, register_user):
    _, headers = register_user(client, "Patient Four", "patient-four@example.com", "patient")
    client.post("/api/summaries", json={"summary": {
        "symptoms": "cough", "duration": "Not reported", "severity": "Not reported", "other_details": "Not reported"
    }, "confirmed": True}, headers=headers)
    with TestClient(app) as caregiver_client:
        caregiver_client.post("/api/register", json={"name": "Caregiver One", "email": "caregiver-one@example.com", "password": "prototype-password-123", "role": "caregiver", "language": "hi-IN"})
        assert caregiver_client.get("/api/summaries").json() == []


def test_summary_share_cannot_be_created_for_wrong_role(client, register_user):
    _, headers = register_user(client, "Patient Five", "patient-five@example.com", "patient")
    summary = client.post("/api/summaries", json={"summary": {
        "symptoms": "cough", "duration": "Not reported", "severity": "Not reported", "other_details": "Not reported"
    }, "confirmed": True}, headers=headers).json()
    with TestClient(app) as recipient:
        recipient.post("/api/register", json={"name": "Caregiver Two", "email": "caregiver-two@example.com", "password": "prototype-password-123", "role": "caregiver", "language": "hi-IN"})
        response = client.post(f"/api/summaries/{summary['id']}/share", json={
            "recipient_email": "caregiver-two@example.com", "recipient_role": "doctor", "consent": True
        }, headers=headers)
        assert response.status_code == 400


def test_account_deletion_requires_login_and_removes_session(client, register_user):
    _, headers = register_user(client, "Patient Six", "patient-six@example.com", "patient")
    response = client.delete("/api/account", headers=headers)
    assert response.status_code == 200
    assert response.json()["deleted"] is True
    assert client.get("/api/me").status_code == 401


def test_gemini_summary_requires_consent_and_server_key(monkeypatch, client, register_user):
    _, headers = register_user(client, "Gemini User", "gemini-user@example.com", "patient")
    monkeypatch.setattr("app.main.GEMINI_API_KEY", "")
    no_consent = client.post("/api/gemini/summary-draft", json={
        "provider_consent": False,
        "reported_text": ["I have a headache."],
    }, headers=headers)
    assert no_consent.status_code == 403
    no_key = client.post("/api/gemini/summary-draft", json={
        "provider_consent": True,
        "reported_text": ["I have a headache."],
    }, headers=headers)
    assert no_key.status_code == 503
    assert "Gemini" in no_key.json()["detail"]


def test_voice_summary_accepts_only_words_present_in_patient_transcript(client, register_user):
    _, headers = register_user(client, "Transcript User", "transcript-user@example.com", "patient")
    response = client.post("/api/voice/summary-draft", json={
        "symptoms": "headache and body pain",
        "duration": "since yesterday",
        "severity": "very severe",
        "other_details": "I am 45 years old",
        "reported_text": ["I have headache and body pain since yesterday."]
    }, headers=headers)
    assert response.status_code == 200
    data = response.json()["summary"]
    assert data["symptoms"] == "headache and body pain"
    assert data["duration"] == "since yesterday"
    assert data["severity"] == "Not reported"
    assert data["other_details"] == "Not reported"


def test_prescription_upload_requires_explicit_ai_consent(monkeypatch, client, register_user):
    _, headers = register_user(client, "Prescription Patient", "prescription-patient@example.com", "patient")
    monkeypatch.setattr("app.main.GEMINI_API_KEY", "test-gemini-key")

    async def should_not_run(*_args):
        raise AssertionError("Gemini must not receive a prescription without explicit consent")

    monkeypatch.setattr("app.main.analyze_prescription", should_not_run)
    response = client.post(
        "/api/prescriptions/upload",
        headers=headers,
        files={"file": ("sample.png", b"\x89PNG\r\n\x1a\nvalid-image-payload", "image/png")},
    )
    assert response.status_code == 403
    assert "consent" in response.json()["detail"].lower()


def test_prescription_upload_uses_gemini_ai_and_returns_reviewable_output(monkeypatch, client, register_user):
    _, headers = register_user(client, "AI Prescription Patient", "ai-prescription@example.com", "patient")
    monkeypatch.setattr("app.main.GEMINI_API_KEY", "test-gemini-key")

    async def fake_analyze(content, mime_type):
        assert content.startswith(b"\x89PNG\r\n\x1a\n")
        assert mime_type == "image/png"
        return {
            "document_type": "prescription",
            "patient_name": "Not clearly visible",
            "doctor_name": "Dr Example",
            "date": "Not clearly visible",
            "medications": [{
                "name": "Medicine A", "strength": "10 mg", "dose": "1 tablet",
                "route": "oral", "frequency": "twice daily", "timing": "after food",
                "duration": "5 days", "instructions": "Not clearly visible",
                "confidence": "medium", "uncertain_parts": ["handwritten duration mark"],
            }],
            "other_instructions": [],
            "unreadable_parts": ["signature unclear"],
            "needs_human_review": True,
        }

    monkeypatch.setattr("app.main.analyze_prescription", fake_analyze)
    response = client.post(
        "/api/prescriptions/upload",
        headers=headers,
        data={"ai_processing_consent": "true"},
        files={"file": ("sample.png", b"\x89PNG\r\n\x1a\nvalid-image-payload", "image/png")},
    )

    assert response.status_code == 201, response.text
    body = response.json()
    assert body["ai_provider"] == "Gemini"
    assert body["ai_analysis"]["medications"][0]["name"] == "Medicine A"
    assert "AI confidence: medium" in body["ai_analysis_text"]
    assert "Human" in body["notice"] or "Compare" in body["notice"]
    saved = client.get("/api/prescriptions", headers=headers).json()
    assert len(saved) == 1
    assert "Medicine A" in saved[0]["ai_analysis_text"]
