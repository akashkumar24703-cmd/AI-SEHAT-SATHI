# SehatSaathi AI — Gemini Voice Agent Prototype

SehatSaathi AI is a responsive healthcare communication website and installable PWA for rural communities, elderly people and first-time smartphone users in India. Its primary experience is **voice-first**: the patient speaks, sees the recognized transcript, and it is sent automatically after a short pause unless the patient edits it or chooses to speak again. Gemini replies with generated speech. Typing is only a fallback.

## Voice architecture

1. The user signs in as a Patient and gives explicit consent before starting the voice service.
2. The browser's SpeechRecognition API listens to the microphone and turns speech into a transcript. Browser support and speech processing can differ by device/browser; Chrome or Edge on `localhost` or HTTPS is recommended.
3. The transcript is displayed before use. It is auto-sent after a 2.5-second review pause; editing the transcript cancels auto-send and the patient can press **Send now** or **Speak again**.
4. The confirmed transcript travels over a same-origin WebSocket to FastAPI. The backend checks emergency phrases before forwarding the text to Gemini.
5. FastAPI connects to the Gemini Live API with `google-genai`. Gemini generates the spoken response audio; FastAPI streams that audio to the browser. The permanent `GEMINI_API_KEY` remains server-side.
6. Gemini Live has server-executed function tools for reading health records, listing sharing permissions, reading Gemini AI prescription analysis, reading reminders, preparing a health summary, sharing/revoking a record, creating/cancelling reminders, opening feature screens and finding nearby healthcare. All write actions use a prepare/read-back/clear-spoken-confirmation flow. A voice summary is checked against the exact confirmed transcript and saved only after a fresh spoken yes.

**Important voice-input distinction:** this prototype uses browser speech recognition for microphone input and Gemini Live for the AI's spoken output. It does not stream raw microphone audio directly into Gemini. The confirmed transcript is what the app sends to Gemini. The browser's speech-recognition processing is controlled by the browser/device and may have separate provider handling; review its privacy settings before using it with sensitive information.

## Features included

- Responsive website and installable PWA sharing one FastAPI backend.
- Patient, caregiver and doctor accounts; caregivers/doctors can see a record only after the patient shares it, and the patient can revoke access.
- Gemini Live spoken agent replies, Hindi, English, Hinglish and Bhojpuri-influenced Hindi prompts.
- Transcript review/correction before each patient statement is sent to Gemini; auto-send after a short pause is cancelled as soon as the transcript is edited.
- Microphone state, pause/resume, end-session, language switching, typed fallback, conversation history and repeat-audio option.
- Server-side emergency phrase check before each confirmed patient turn is forwarded; alert categories include chest pain, severe breathing difficulty, stroke-like signs, unconsciousness, seizures, severe allergic reactions and uncontrolled bleeding. India emergency numbers 112 / 108 are displayed.
- Source-faithful Gemini summary drafts; missing information stays `Not reported`; patient confirmation is required before saving.
- Encrypted health-summary fields, conversation history, prescription bytes, AI prescription analysis and reminder details using Fernet encryption. Passwords use salted PBKDF2-HMAC-SHA256 hashes.
- Prescription uploads (PNG/JPG/WEBP/PDF), Gemini multimodal AI reading, editable AI analysis, and manual medicine verification before reminders.
- Browser reminders while the app is open. This prototype does **not** guarantee alarms when the browser is closed or the device is powered off.
- Nearby hospitals, clinics, doctors and pharmacies from OpenStreetMap/Overpass. Location is requested only after the user starts the finder and coordinates are not stored.
- PWA manifest, service-worker shell caching and an encrypted IndexedDB queue for offline summary drafts. API responses and health records are not cached by the service worker.
- Alembic migration, Dockerfile, PostgreSQL compose setup and Pytest tests.

## Interface style and navigation

The frontend uses a playful neo-brutalist visual system throughout the landing page and signed-in workspace: warm paper backgrounds, mint/lavender/yellow accents, bold ink outlines, hard offset shadows, high-contrast action buttons, and a friendly kawaii care mascot. On desktop, the signed-in app uses a persistent left navigation rail with a roomy feature workspace; on smaller screens, the navigation becomes a horizontally scrollable tab row. Cards, forms, transcript review, anatomy education, records, sharing, AI prescription review, reminders, nearby-care results and conversation history share the same component styling. The PWA icons and browser theme follow the mascot branding.

## Requirements

- Python 3.11 or newer (the app has also been run in a Python 3.14 virtual environment; check third-party package wheel availability on your system).
- A Gemini API key from Google AI Studio with Gemini API access enabled.
- A modern browser with microphone access. Chrome/Edge recommended for browser SpeechRecognition; use HTTPS when deployed. `localhost` is accepted by browsers for local microphone testing.
- PostgreSQL for shared deployments, or SQLite for local development.
- Google Gemini API access for multimodal prescription reading (the user must explicitly consent before a document is sent).

## 1. Create a Gemini API key

Create a Gemini API key in [Google AI Studio](https://aistudio.google.com/app/apikey). Copy `.env.example` to `.env` and set `GEMINI_API_KEY`.

```env
GEMINI_API_KEY=your_gemini_api_key
GEMINI_API_VERSION=v1beta
GEMINI_LIVE_MODEL=gemini-3.8-live
GEMINI_TEXT_MODEL=gemini-3.8-flash
GEMINI_VOICE=Kore
```

The Gemini Live API is served on the `v1beta` endpoint. The project pins `GEMINI_API_VERSION=v1beta` explicitly because recent `google-genai` SDK releases default to `v1`, where Live API isn't available. If your Google AI Studio project does not have access to the configured model, choose a Live API model listed as available to your key in the official Gemini model catalogue and update `GEMINI_LIVE_MODEL`.

**Never paste the key into HTML, JavaScript, a mobile app bundle, screenshots, or source control.** FastAPI reads it from `.env`; the browser communicates only with this app's same-origin WebSocket. Do not commit `.env`.

## 2. Run locally on Windows

Open PowerShell in the extracted `sehatsaathi-ai` project directory:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

If you already created `.venv` with Python 3.14, you can activate that environment instead of recreating it, then install the requirements. If you see a missing-module error, run the install command above inside the activated environment.

Generate local secrets:

```powershell
python -c "import secrets; print(secrets.token_urlsafe(48))"
python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
```

Paste those values into `.env` as `SECRET_KEY` and `DATA_ENCRYPTION_KEY`. Also paste your Gemini API key into `GEMINI_API_KEY`. Then start the server:

```powershell
python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Open <http://127.0.0.1:8000>, register a Patient test account, check the Gemini voice consent box, and press **Tap to talk to SehatSaathi**. Allow microphone access. The agent greets you and waits for your response. After each recognized utterance, the transcript appears for 2.5 seconds and is then auto-sent. Edit the transcript to pause auto-send, press **Send now** to send the correction, or press **Speak again** to discard it.

Gemini API billing/quotas are separate from a ChatGPT subscription. A missing key, model access issue, unavailable browser speech recognition or API limit produces a visible error rather than a fabricated AI response.

## 3. PostgreSQL and migrations

Set `POSTGRES_PASSWORD` in your environment/deployment secrets, then run:

```bash
docker compose up --build
```

The Docker web container runs `alembic upgrade head` before Uvicorn. For a non-Docker deployment, configure:

```env
DATABASE_URL=postgresql+psycopg://USER:PASSWORD@HOST:5432/DBNAME
AUTO_CREATE_TABLES=false
SESSION_HTTPS_ONLY=true
```

Run `alembic upgrade head` and start Uvicorn behind a correctly configured HTTPS reverse proxy.

## 4. AI prescription reading and medicine reminders

Prescription images and PDFs are sent to the configured Google Gemini model only after the patient checks the explicit AI-processing consent box. Gemini returns a structured reading of visible fields and flags uncertainty; it must not infer medicine names, strengths, doses, routes or schedules. AI output is only a reading aid and can be wrong. A patient must compare every medicine detail with the original prescription and confirm it before creating a reminder. The app does not recommend medicines or generate dosing instructions. If Gemini is not configured, uploads fail with a clear configuration message.

## 5. Nearby healthcare finder

The facility finder sends the user's coordinates to the configured OpenStreetMap Overpass endpoint only after browser geolocation permission. OSM entries may be incomplete or outdated; verify services and availability directly before travelling. This is not an emergency dispatch service.

## 6. Voice commands for app features

While the Gemini voice session is connected, the patient can ask in Hindi, English or Hinglish. Examples:

- **Health records:** “Mere saved health records padh kar sunao” / “Is conversation ka health summary banao aur mujhe sunao.”
- **Sharing:** “Meri sharing permissions batao” / “Summary 2 ko doctor@example.com ke saath share karna hai.” The agent reads the exact recipient and record back, then waits for a fresh spoken yes before changing access.
- **Prescriptions:** “Mera prescription padh kar sunao.” To add a new prescription, the agent opens the prescription screen; the patient must select the photo or PDF. The agent can then read the AI prescription analysis, which must be checked against the original.
- **Medicine reminders:** “Mere reminders batao” / “Prescription 1 ke mutabik reminder set karne mein madad karo.” The patient must supply and verify the exact medicine, dose and times from the original prescription; the agent must read them back and receive spoken confirmation before saving. It never calculates or recommends a dose.
- **Nearby care:** “Mere paas hospital aur clinic dhoondo.” The browser asks for location permission; coordinates are used for the search and are not saved by this feature.

The voice agent can read and manage the signed-in **patient's own** records and permissions. It cannot upload a physical prescription image by voice alone: a file still needs to be selected on screen. Health-summary saves, shares/revocations and reminder create/cancel operations require explicit spoken confirmation. Nearby-care results are read-only.

## 7. Tests

```powershell
pytest -q
```

Tests cover emergency keyword categories, server-side safety gating, Gemini consent/key checks, transcript grounding, multi-turn Live receiving, Hindi/English spoken-confirmation checks, voice tool record access, confirmation-before-save, encrypted-at-rest helpers, consent-controlled sharing and role-based visibility.

## 8. Privacy and production hardening

This is a functional prototype, **not a clinically validated product or certification of DPDP Act / DPDP Rules compliance**. Before handling real patient data:

- Have qualified Indian counsel review applicable privacy, health-sector, consumer and medical-device obligations.
- Provide translated, itemised notices and obtain separate, affirmative consent for voice processing, records, uploads and each share.
- Use a secrets manager/KMS for `SECRET_KEY`, `DATA_ENCRYPTION_KEY` and `GEMINI_API_KEY`; enforce HTTPS, secure cookies, key rotation, backups and least-privilege database access.
- Add clinician credential verification, audit logs, rate limits, account recovery, incident response, backup deletion/retention workflows, malware scanning and upload quarantine.
- Perform threat modelling, penetration testing, accessibility testing, privacy review, clinician-led usability and safety validation before any real clinical deployment.
- Do not use real patient details in test accounts or demonstrations.

The Gemini Live receive loop is re-entered after each `turn_complete` event so multi-turn conversations continue after the opening greeting. A regression test covers this behavior.

The confirmed transcript is sent to Gemini after server-side emergency checks. Gemini generates spoken audio that the browser plays. A transcript can still contain sensitive health information, so the consent notice should be read and understood before use. The app does not send the permanent API key to the browser.

## 9. Main API endpoints

| Area | Endpoint | Purpose |
|---|---|---|
| Auth | `POST /api/register`, `POST /api/login`, `POST /api/logout`, `GET /api/me` | Accounts and sessions |
| Gemini voice | `WS /ws/gemini` | Authenticated Gemini Live audio bridge with server-executed read/write tools and explicit confirmation for writes |
| Safety | `POST /api/triage` | Server-side emergency phrase check before each agent response |
| Summary | `POST /api/gemini/summary-draft`, `POST /api/summaries`, `GET /api/summaries` | Gemini extraction draft, patient confirmation and records |
| Consent | `POST /api/summaries/{id}/share`, `GET /api/shares`, `DELETE /api/shares/{id}` | Patient-controlled sharing |
| History | `GET/PUT/DELETE /api/conversation` | Encrypted conversation history |
| Prescription | `POST /api/prescriptions/upload`, `GET /api/prescriptions` | Upload and Gemini AI reading |
| Reminder | `POST /api/reminders`, `GET /api/reminders`, `DELETE /api/reminders/{id}` | Verified reminders |
| Finder | `GET /api/facilities?latitude=...&longitude=...` | OpenStreetMap healthcare search |
| Privacy | `DELETE /api/account` | Self-service account/data deletion |

All state-changing authenticated APIs except login/register require the session CSRF token returned by `GET /api/csrf`. The frontend adds it automatically. The Gemini WebSocket checks the authenticated session, CSRF token and affirmative provider consent before connecting.

## 10. Known limitations

- The microphone transcript depends on browser SpeechRecognition support and quality. On browsers without it, the user can type and Gemini still replies with generated audio. The transcript is auto-sent after a short review pause unless edited or discarded.
- Gemini Live requires internet access. Offline mode stores drafts locally, but it cannot provide a live voice conversation offline.
- Hindi/English mixed speech and Bhojpuri-influenced speech are best-effort. There is no separate validated Bhojpuri speech model in this prototype. Test with speakers from target communities before deployment.
- Transcription is a guide, not a perfect record. The editable transcript confirmation is required before the backend forwards a user turn to Gemini.
- Emergency keyword rules cannot rule out emergencies and can miss unfamiliar wording. If someone feels seriously unwell, contact emergency services or a clinician regardless of the alert result.
- Reminder notifications run while the app is open; they are not a guaranteed alarm service.
- Facility data and Gemini AI prescription analysis depend on external services and may fail gracefully.

## Interactive 3D anatomy explorer

The voice workspace includes the supplied AVRcontent Sketchfab model in the right-hand panel beside the microphone. It uses the official Sketchfab Viewer API (click picking with the slow/precise mode for the animated high-polygon model), reads the clicked node/material label, maps known anatomy names, and sends an educational question to the connected Gemini Live session. If a click is made before the voice session starts, the selected question is queued until the greeting finishes. Labeled shortcuts are provided as a fallback for model parts whose internal mesh names are not anatomical. Ambiguous mesh names are never guessed by the assistant. The model is externally hosted by Sketchfab and requires an internet connection; attribution to AVRcontent and Sketchfab is retained.

The model is for general anatomy education only. Gemini is instructed not to diagnose or give personal treatment advice from a selected model part.
#   A I - S E H A T - S A T H I  
 