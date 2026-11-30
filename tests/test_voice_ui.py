
def test_homepage_is_voice_first_and_exposes_transcript_review(client):
    response = client.get("/")
    assert response.status_code == 200
    page = response.text
    assert "Start SehatSaathi live voice agent" in page
    assert "voiceProcessingConsent" in page
    assert "transcriptReview" in page
    assert "confirmTranscriptBtn" in page
    assert "Tap to talk to SehatSaathi" in page
    assert "Google Gemini" in page
    assert "OpenAI" not in page
    assert 'class="kawaii-mascot"' in page
    assert "Read with Gemini AI" in page
    assert "prescriptionAiConsent" in page
    assert "OCR" not in page


def test_pwa_manifest_and_service_worker_are_available(client):
    manifest = client.get("/manifest.webmanifest")
    worker = client.get("/sw.js")
    assert manifest.status_code == 200
    assert manifest.json()["display"] == "standalone"
    assert worker.status_code == 200
    assert "Never cache sensitive API responses" in worker.text
    assert "sehatsaathi-shell-v7-complete-neo-ui" in worker.text
    assert "https://api.openai.com" not in worker.text and "OpenAI" not in worker.text



def test_sketchfab_anatomy_viewer_is_integrated_as_clickable_voice_feature(client):
    from pathlib import Path

    project_root = Path(__file__).resolve().parents[1]
    response = client.get("/")
    assert response.status_code == 200
    page = response.text
    js = (project_root / "app" / "static" / "js" / "app.js").read_text(encoding="utf-8")
    css = (project_root / "app" / "static" / "css" / "styles.css").read_text(encoding="utf-8")
    assert 'id="anatomyViewer"' in page
    assert "9b0b079953b840bc9a13f524b60041e4" in js
    assert 'data-anatomy-part="Heart"' in page
    assert "static.sketchfab.com/api/sketchfab-viewer-1.12.1.js" in page
    assert "Interactive Sketchfab anatomy panel" in css
    assert "https://static.sketchfab.com" in response.headers.get("content-security-policy", "")
    assert "https://sketchfab.com" in response.headers.get("content-security-policy", "")


def test_anatomy_clicks_are_sent_to_gemini_only_as_educational_questions():
    from pathlib import Path

    js = (Path(__file__).resolve().parents[1] / "app" / "static" / "js" / "app.js").read_text(encoding="utf-8")
    prompt = (Path(__file__).resolve().parents[1] / "app" / "main.py").read_text(encoding="utf-8")
    assert 'api.addEventListener("click"' in js
    assert '{ pick: "slow" }' in js
    assert "This is general anatomy education only" in js
    assert "Do not guess" in js
    assert "ANATOMY EDUCATION" in prompt
