(() => {
  "use strict";

  const $ = (selector) => document.querySelector(selector);
  const ui = {
    authPanel: $("#authPanel"), appPanel: $("#appPanel"), loginForm: $("#loginForm"), registerForm: $("#registerForm"),
    authMessage: $("#authMessage"), language: $("#languageSelect"), logout: $("#logoutBtn"), install: $("#installBtn"),
    startVoice: $("#startVoiceBtn"), pauseVoice: $("#pauseVoiceBtn"), stopVoice: $("#stopVoiceBtn"), microphoneStatus: $("#microphoneStatus"),
    flowPanel: $("#flowPanel"), answerText: $("#answerText"), flowQuestion: $("#flowQuestion"), flowStatus: $("#flowStatus"),
    confirmAnswer: $("#confirmAnswerBtn"), skipAnswer: $("#skipAnswerBtn"), recordAnswer: $("#recordAnswerBtn"),
    emergency: $("#emergencyAlert"), summary: $("#summaryPanel"), summaryStatus: $("#summaryStatus"), toast: $("#toast")
  };

  const copy = {
    "hi-IN": {
      greeting: "Namaste! Main SehatSaathi AI hoon. Aap batayein, aapko kya pareshani ho rahi hai?",
      hero: "Bolkar batayein. SehatSaathi aapki baat ko ek simple health summary mein badalne mein madad karega.",
      questions: ["Aaj aapko kya pareshani ho rahi hai?", "Yeh pareshani kab se hai?", "Takleef halki, madhyam ya bahut zyada hai?", "Koi aur baat batana chahenge?"],
      mic: "Bolne ke liye dabayein", repeat: "Awaaz saaf nahi aayi. Kripya dobara boliye ya type kijiye.",
      thank: "Dhanyavaad. Aapne jo bataya hai, use yahan likh diya hai.",
      ui: { assistantHint: "Aap Hindi ya English ko mix karke naturally bol sakte hain.", voiceHeading: "आवाज़ सहायक", voiceReady: "सुनने के लिए तैयार", navTalk: "बात करें", navRecords: "स्वास्थ्य रिकॉर्ड", navShare: "साझा करना", navPrescriptions: "पर्चे", navReminders: "दवा रिमाइंडर", navNearby: "नज़दीकी इलाज", navHistory: "बातचीत", transcriptLabel: "पहचाने गए शब्द जाँचें या सुधारें", summaryKicker: "आपका स्वास्थ्य सारांश", summaryHeading: "सहेजने से पहले जाँचें", fieldSymptoms: "आपने क्या बताया", fieldDuration: "कब से", fieldSeverity: "तकलीफ़ कितनी है", fieldOther: "अन्य जानकारी", summaryDisclaimer: "यह सारांश केवल आपकी बताई जानकारी दर्ज करता है। यह बीमारी की पहचान या इलाज की सलाह नहीं देता। छूटी जानकारी को Not reported लिखा जाएगा।", readSummary: "🔊 सारांश सुनें", editAnswers: "जवाब सुधारें", saveSummary: "मैं पुष्टि करता/करती हूँ — सेव करें", confirmContinue: "पुष्टि करें और आगे बढ़ें", skipAnswer: "बताया नहीं / छोड़ें", recordAnswer: "🎙 जवाब रिकॉर्ड करें", stepLabel: "चरण" },
      summaryLabels: { symptoms: "आपने क्या बताया", duration: "कब से", severity: "तकलीफ़", other: "अन्य जानकारी" },
      emergencyTitle: "संभावित आपात स्थिति — तुरंत चिकित्सा सहायता लें", emergencyMessage: "आपके बताए शब्दों में आपात स्थिति का संकेत हो सकता है। यह ऐप जाँच या निदान नहीं कर सकता। भारत में अभी 112 या 108 पर कॉल करें, या पास के व्यक्ति से तुरंत मदद माँगें। इस ऐप के लिए मदद लेने में देर न करें।"
    },
    "en-IN": {
      greeting: "Namaste! I am SehatSaathi AI. Please tell me what health concern you are experiencing.",
      hero: "Speak naturally. SehatSaathi helps turn your words into a simple health summary.",
      questions: ["What is troubling you today?", "How long have you been experiencing this?", "Would you describe it as mild, moderate or severe?", "Is there anything else you would like to add?"],
      mic: "Tap to speak", repeat: "I could not hear that clearly. Please repeat or type your answer.",
      thank: "Thank you. I have recorded only what you told me.",
      ui: { assistantHint: "Speak naturally in Hindi, English or a mix of both.", voiceHeading: "VOICE ASSISTANT", voiceReady: "Ready to listen", navTalk: "Talk", navRecords: "Health records", navShare: "Sharing", navPrescriptions: "Prescriptions", navReminders: "Reminders", navNearby: "Nearby care", navHistory: "Conversation", transcriptLabel: "Review or correct what was heard", summaryKicker: "YOUR HEALTH SUMMARY", summaryHeading: "Please review each detail", fieldSymptoms: "What you reported", fieldDuration: "How long", fieldSeverity: "Severity", fieldOther: "Other details", summaryDisclaimer: "This summary records only your answers. It does not diagnose or recommend treatment. Missing details remain Not reported.", readSummary: "🔊 Read summary aloud", editAnswers: "Edit answers", saveSummary: "I confirm — save summary", confirmContinue: "Confirm and continue", skipAnswer: "Not reported / Skip", recordAnswer: "🎙 Record answer", stepLabel: "STEP" },
      summaryLabels: { symptoms: "What you reported", duration: "Duration", severity: "Severity", other: "Other details" },
      emergencyTitle: "Possible emergency — get medical help now", emergencyMessage: "Your words include a possible emergency warning sign. This app cannot assess or diagnose it. Call 112 or 108 in India now, or ask someone nearby to contact emergency services. Do not delay for this app."
    },
    "hinglish": {
      greeting: "Namaste! Main SehatSaathi AI hoon. Aap batao, aapko kya health problem ho rahi hai?",
      hero: "Aap naturally Hinglish mein bol sakte hain. Main aapki baat ko health summary mein arrange karunga.",
      questions: ["Aaj aapko kya problem ho rahi hai?", "Ye problem kab se hai?", "Problem mild, medium ya severe hai?", "Koi aur detail add karna chahoge?"],
      mic: "Tap karke bolo", repeat: "Voice clear nahi aayi. Ek baar phir bolo ya type kar do.",
      thank: "Thanks. Maine wahi record kiya jo aapne bataya.",
      ui: { assistantHint: "Aap Hindi, English ya mix language mein naturally bol sakte hain.", voiceHeading: "VOICE ASSISTANT", voiceReady: "Sunne ke liye ready", navTalk: "Baat karein", navRecords: "Health records", navShare: "Share karna", navPrescriptions: "Prescriptions", navReminders: "Medicine reminders", navNearby: "Nearby care", navHistory: "Conversation", transcriptLabel: "Jo suna gaya hai use check ya correct karein", summaryKicker: "AAPKI HEALTH SUMMARY", summaryHeading: "Save karne se pehle review karein", fieldSymptoms: "Aapne kya bataya", fieldDuration: "Kab se", fieldSeverity: "Problem kitni hai", fieldOther: "Extra details", summaryDisclaimer: "Ye summary sirf aapke answers record karti hai. Ye diagnosis ya treatment advice nahi deti. Missing details Not reported rahengi.", readSummary: "🔊 Summary suno", editAnswers: "Answers edit karo", saveSummary: "Confirm karke save karo", confirmContinue: "Confirm aur continue", skipAnswer: "Not reported / Skip", recordAnswer: "🎙 Answer record karo", stepLabel: "STEP" },
      summaryLabels: { symptoms: "Aapne kya bataya", duration: "Kab se", severity: "Severity", other: "Extra details" },
      emergencyTitle: "Possible emergency — abhi medical help lein", emergencyMessage: "Aapke words mein emergency ka signal ho sakta hai. Ye app diagnosis nahi kar sakta. India mein abhi 112 ya 108 call karein ya paas ke kisi person se turant help lein. App ke liye delay mat karein."
    },
    "bho-IN": {
      greeting: "Pranam! Main SehatSaathi AI bani. Aap bataeen, ka pareshani ba?",
      hero: "Aap apni boli mein batayi. Hum aapki baat ke aadhaar par saral health summary banayenge.",
      questions: ["Aaj ka pareshani ba?", "Ee pareshani kab se ba?", "Takleef kam, madhyam, ki bahut jaada ba?", "Kuch aur bataye ke ba?"],
      mic: "Bole ke khatir dabayi", repeat: "Awaaz saaf na sunayi di. Dobara boli ya type kari.",
      thank: "Dhanyavaad. Aap jo bataye hain, wahi likhal gayil ba.",
      ui: { assistantHint: "Aap Hindi, English ya apni boli mein aaram se boli.", voiceHeading: "आवाज़ सहायक", voiceReady: "सुने खातिर तैयार", navTalk: "बात करीं", navRecords: "स्वास्थ्य रिकॉर्ड", navShare: "साझा करीं", navPrescriptions: "दवाई के पर्चा", navReminders: "दवाई याद दिलाई", navNearby: "नज़दीक इलाज", navHistory: "बातचीत", transcriptLabel: "सुनल बात के जाँचीं या सुधारीं", summaryKicker: "रउआ के स्वास्थ्य सारांश", summaryHeading: "सेव करे से पहिले जाँचीं", fieldSymptoms: "रउआ का बतवनी", fieldDuration: "कब से", fieldSeverity: "तकलीफ कतना बा", fieldOther: "दूसर जानकारी", summaryDisclaimer: "ई सारांश खाली रउआ के बतावल बात लिखेला। ई बीमारी के पहचान या इलाज के सलाह ना देला। जे जानकारी ना मिलल, उ Not reported रही।", readSummary: "🔊 सारांश सुनीं", editAnswers: "जवाब सुधारीं", saveSummary: "पुष्टि करके सेव करीं", confirmContinue: "पुष्टि करके आगे बढ़ीं", skipAnswer: "न बतावल / छोड़ दीं", recordAnswer: "🎙 जवाब रिकॉर्ड करीं", stepLabel: "चरण" },
      summaryLabels: { symptoms: "रउआ का बतवनी", duration: "कब से", severity: "तकलीफ", other: "दूसर जानकारी" },
      emergencyTitle: "संभावित आपात स्थिति — तुरंत चिकित्सा मदद लीं", emergencyMessage: "रउआ के बतावल बात में आपात स्थिति के संकेत हो सकेला। ई ऐप जाँच या निदान ना कर सकेला। भारत में अभी 112 या 108 पर फोन करीं, या पास के आदमी से तुरंत मदद माँगीं। ऐप खातिर मदद लेवे में देरी मत करीं।"
    }
  };

  let csrfToken = "";
  let currentUser = null;
  let currentLanguage = "hi-IN";
  let currentStep = 0;
  let answers = [];
  let summaryDraft = null;
  let mediaRecorder = null;
  let mediaChunks = [];
  let recognition = null;
  let recording = false;
  let paused = false;
  let audioStream = null;
  let lastSpoken = "";
  let conversation = [];
  let activePrescriptionId = null;
  let reminderToastKeys = new Set();
  let installPrompt = null;
  let geminiSocket = null;
  let realtimeConnected = false;
  let realtimePaused = false;
  let realtimeUserTurns = [];
  let latestUserTranscript = "";
  let waitingForTranscriptConfirmation = false;
  let agentRecognition = null;
  let audioContext = null;
  let audioNextStart = 0;
  let autoSendTranscriptTimer = null;
  let anatomyViewerApi = null;
  let anatomyViewerInitialized = false;
  let anatomyNodesById = new Map();
  let pendingAnatomyPrompt = "";
  let anatomyGreetingComplete = false;
  let lastAnatomyClickAt = 0;
  let suppressRecognitionRestart = false;

  const stepKeys = ["symptoms", "duration", "severity", "other_details"];
  const getCopy = () => copy[currentLanguage] || copy["hi-IN"];

  async function refreshCsrf() {
    const response = await fetch("/api/csrf", { credentials: "same-origin" });
    const data = await response.json();
    csrfToken = data.csrf_token || "";
  }

  async function api(url, options = {}) {
    const headers = new Headers(options.headers || {});
    if (csrfToken && !["GET", "HEAD"].includes((options.method || "GET").toUpperCase())) headers.set("X-CSRF-Token", csrfToken);
    if (!(options.body instanceof FormData) && options.body && !headers.has("Content-Type")) headers.set("Content-Type", "application/json");
    const response = await fetch(url, { ...options, headers, credentials: "same-origin" });
    let data = {};
    const contentType = response.headers.get("content-type") || "";
    if (contentType.includes("application/json")) data = await response.json();
    else if (!response.ok) data = { detail: await response.text() };
    if (!response.ok) throw new Error(data.detail || `Request failed (${response.status})`);
    return data;
  }

  function setStatus(node, message, error = false) {
    if (!node) return;
    node.textContent = message || "";
    node.classList.toggle("error", Boolean(error));
  }

  function toast(message) {
    ui.toast.textContent = message;
    ui.toast.classList.add("show");
    window.clearTimeout(toast.timer);
    toast.timer = window.setTimeout(() => ui.toast.classList.remove("show"), 3200);
  }

  function localTime() {
    return new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" });
  }

  function addMessage(role, text, spoken = false) {
    if (!text) return;
    conversation.push({ role, text, time: new Date().toISOString(), spoken });
    if (conversation.length > 100) conversation = conversation.slice(-100);
    renderHistory();
    if (currentUser) saveConversation().catch(() => {});
  }

  async function saveConversation() {
    if (!currentUser) return;
    await api("/api/conversation", { method: "PUT", body: JSON.stringify({ messages: conversation.map(({ role, text, time }) => ({ role, text, time })) }) });
  }

  function renderHistory() {
    const target = $("#historyList");
    if (!target) return;
    target.replaceChildren();
    if (!conversation.length) {
      const empty = document.createElement("div"); empty.className = "empty-state"; empty.textContent = "No conversation yet."; target.append(empty); return;
    }
    conversation.slice(-30).forEach((item) => {
      const bubble = document.createElement("div"); bubble.className = `history-item ${item.role === "user" ? "user" : ""}`;
      const role = document.createElement("strong"); role.textContent = item.role === "user" ? "You" : "SehatSaathi";
      const text = document.createElement("p"); text.textContent = item.text;
      const time = document.createElement("time"); time.textContent = item.time ? new Date(item.time).toLocaleString() : "";
      bubble.append(role, text, time);
      if (item.role !== "user") {
        const repeat = document.createElement("button"); repeat.type = "button"; repeat.className = "button button-ghost"; repeat.textContent = "🔊 Play audio"; 
        repeat.addEventListener("click", () => speak(item.text)); bubble.append(repeat);
      }
      target.append(bubble);
    });
  }

  function setLanguage(language, save = true) {
    if (!copy[language]) language = "hi-IN";
    currentLanguage = language;
    ui.language.value = language;
    const pack = getCopy();
    $("#assistantGreeting").textContent = pack.greeting;
    $("#assistantHint").textContent = pack.ui.assistantHint;
    $("#heroText").textContent = pack.hero;
    $("#micLabel").textContent = pack.mic;
    document.querySelectorAll("[data-i18n]").forEach((element) => {
      const key = element.dataset.i18n;
      if (pack.ui[key]) element.textContent = pack.ui[key];
    });
    if (currentUser && save) api("/api/me/language", { method: "PATCH", body: JSON.stringify({ language }) }).catch(() => {});
    if (realtimeConnected && !waitingForTranscriptConfirmation) {
      const languageInstruction = language === "en-IN" ? "Please use simple Indian English from now on." : language === "hinglish" ? "Please use natural Hinglish, mixing Hindi and English like I do." : language === "bho-IN" ? "Please use simple Bhojpuri-influenced Hindi where natural; do not exaggerate the dialect." : "Please use simple Hindi from now on.";
      sendGeminiMessage(languageInstruction);
    }
    if (!ui.flowPanel.hidden) updateFlowQuestion();
  }

  function setAuthenticated(user) {
    document.body.classList.add("is-authenticated");
    currentUser = user;
    try { sessionStorage.setItem("ss-user", JSON.stringify(user)); } catch {}
    ui.authPanel.hidden = true;
    ui.appPanel.hidden = false;
    ui.logout.hidden = false;
    $("#welcomeName").textContent = `Namaste, ${user.name}!`;
    $("#welcomeSub").textContent = user.role === "patient" ? "Aap apni baat bolkar health summary bana sakte hain." : user.role === "doctor" ? "You can review only the summaries patients have shared with you." : "You can view only the information the patient has shared with you.";
    $("#userRole").textContent = user.role.charAt(0).toUpperCase() + user.role.slice(1);
    $("#roleLabel").textContent = user.role === "patient" ? "PATIENT SPACE" : user.role === "doctor" ? "DOCTOR SPACE" : "CAREGIVER SPACE";
    $("#userInitial").textContent = (user.name || "S").trim().charAt(0).toUpperCase();
    document.querySelectorAll(".patient-only").forEach((node) => node.hidden = user.role !== "patient");
    $("#startVoiceBtn").disabled = user.role !== "patient";
    $("#micLabel").textContent = user.role === "patient" ? getCopy().mic : "Patient accounts can create a summary";
    setLanguage(user.language || currentLanguage, false);
    if (user.role === "patient") {
      loadRecords(); loadShares(); loadPrescriptions(); loadReminders();
    } else {
      loadRecords();
    }
    loadConversation();
    retryOfflineSummaries();
    initAnatomyViewer();
  }

  function setUnauthenticated() {
    document.body.classList.remove("is-authenticated");
    pendingAnatomyPrompt = "";
    currentUser = null;
    try { sessionStorage.removeItem("ss-user"); } catch {}
    ui.appPanel.hidden = true;
    ui.authPanel.hidden = false;
    ui.logout.hidden = true;
    ui.flowPanel.hidden = true;
    ui.summary.hidden = true;
    ui.emergency.hidden = true;
    $("#loginTab").classList.add("active"); $("#registerTab").classList.remove("active");
    ui.loginForm.hidden = false; ui.registerForm.hidden = true;
  }

  async function loadConversation() {
    try {
      const data = await api("/api/conversation");
      conversation = data.messages || [];
      renderHistory();
    } catch { conversation = []; renderHistory(); }
  }

  function showSection(id) {
    document.querySelectorAll(".app-section").forEach((section) => {
      const isActive = section.id === id;
      section.hidden = !isActive;
      section.classList.toggle("active-section", isActive);
    });
    document.querySelectorAll(".nav-item").forEach((button) => {
      const active = button.dataset.target === id;
      button.classList.toggle("active", active);
      if (active) button.setAttribute("aria-current", "page");
      else button.removeAttribute("aria-current");
    });
    if (id === "recordsSection") loadRecords();
    if (id === "shareSection") { loadRecords(); loadShares(); }
    if (id === "prescriptionsSection") loadPrescriptions();
    if (id === "remindersSection") loadReminders();
  }

  function updateFlowQuestion() {
    const text = getCopy().questions[currentStep];
    $("#flowQuestion").textContent = text;
    $("#flowStepLabel").textContent = `${getCopy().ui.stepLabel} ${currentStep + 1} / 4`;
    $("#flowCounter").textContent = `${currentStep + 1} / 4`;
    const progress = $("#flowProgress");
    progress.classList.remove("progress-25", "progress-50", "progress-75", "progress-100");
    progress.classList.add(`progress-${(currentStep + 1) * 25}`);
    ui.answerText.placeholder = currentLanguage === "en-IN" ? (currentStep === 0 ? "Describe your symptoms in your own words…" : "Your answer will appear here…") : currentLanguage === "hinglish" ? (currentStep === 0 ? "Apni problem apne words mein batao…" : "Aapka answer yahan aayega…") : (currentStep === 0 ? "Apni pareshani apne shabdon mein batayein…" : "Aapka jawab yahan dikhega…");
    ui.answerText.value = answers[currentStep] && answers[currentStep] !== "Not reported" ? answers[currentStep] : "";
  }

  async function beginFlow() {
    currentStep = 0; answers = []; summaryDraft = null;
    ui.emergency.hidden = true; ui.summary.hidden = true; ui.flowPanel.hidden = false;
    updateFlowQuestion();
    addMessage("assistant", getCopy().greeting);
    if ($("#voiceProcessingConsent").checked) await speak(getCopy().greeting);
    await startRecording();
  }

  function getRecognitionLanguage() {
    if (currentLanguage === "en-IN") return "en-IN";
    return "hi-IN"; // Hinglish and Bhojpuri-influenced Hindi use Hindi recognition as best-effort.
  }

  async function startRecording() {
    if (!currentUser || currentUser.role !== "patient" || recording) return;
    if (!$("#voiceProcessingConsent").checked) {
      setStatus(ui.flowStatus, "Please enable voice-processing consent to use the microphone. You can also type your answer without enabling it.", true);
      ui.microphoneStatus.textContent = "Microphone is off. Enable voice-processing consent or type your answer.";
      return;
    }
    recording = true; paused = false; mediaChunks = []; lastSpoken = "";
    ui.startVoice.classList.add("recording"); ui.startVoice.setAttribute("aria-label", "Stop voice recording");
    ui.microphoneStatus.textContent = "Listening… Tap Stop when you have finished speaking.";
    ui.pauseVoice.disabled = false; ui.stopVoice.disabled = false;
    ui.recordAnswer.disabled = true;
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (SpeechRecognition) {
      try {
        recognition = new SpeechRecognition();
        recognition.lang = getRecognitionLanguage();
        recognition.continuous = false;
        recognition.interimResults = true;
        recognition.maxAlternatives = 1;
        recognition.onresult = (event) => {
          let finalText = "";
          for (let i = event.resultIndex; i < event.results.length; i++) {
            if (event.results[i].isFinal) finalText += event.results[i][0].transcript;
          }
          if (finalText) lastSpoken = (lastSpoken + " " + finalText).trim();
          const interim = event.results[event.results.length - 1]?.[0]?.transcript || "";
          ui.microphoneStatus.textContent = finalText ? "Speech recognized. Stop recording to review it." : `Listening: ${interim}`;
        };
        recognition.onerror = (event) => { if (event.error !== "no-speech" && event.error !== "aborted") ui.microphoneStatus.textContent = "Browser voice recognition had a problem. Cloud recognition or typing may still work."; };
        recognition.start();
      } catch { recognition = null; }
    }
    try {
      audioStream = await navigator.mediaDevices.getUserMedia({ audio: { echoCancellation: true, noiseSuppression: true, autoGainControl: true } });
      const mime = ["audio/webm;codecs=opus", "audio/webm", "audio/mp4"].find((type) => window.MediaRecorder && MediaRecorder.isTypeSupported(type));
      mediaRecorder = new MediaRecorder(audioStream, mime ? { mimeType: mime } : undefined);
      mediaRecorder.ondataavailable = (event) => { if (event.data.size) mediaChunks.push(event.data); };
      mediaRecorder.start();
    } catch (error) {
      // SpeechRecognition may still function even when MediaRecorder permission is unavailable.
      if (!recognition) {
        setStatus(ui.flowStatus, "Microphone permission is unavailable. Please allow microphone access or type your answer.", true);
        ui.microphoneStatus.textContent = "Microphone unavailable. You can type your answer below.";
      }
    }
  }

  async function stopRecording() {
    if (!recording) return;
    recording = false; paused = false;
    try { recognition?.stop(); } catch {}
    recognition = null;
    if (mediaRecorder && mediaRecorder.state !== "inactive") mediaRecorder.stop();
    if (audioStream) audioStream.getTracks().forEach((track) => track.stop());
    audioStream = null; mediaRecorder = null;
    ui.startVoice.classList.remove("recording"); ui.startVoice.setAttribute("aria-label", "Start voice health summary");
    ui.pauseVoice.disabled = true; ui.stopVoice.disabled = true; ui.recordAnswer.disabled = false;
    ui.pauseVoice.textContent = "Pause";
    ui.microphoneStatus.textContent = "Recording stopped. Review the recognized text before confirming.";
    if (lastSpoken) {
      ui.answerText.value = (ui.answerText.value ? ui.answerText.value + " " : "") + lastSpoken;
      ui.answerText.focus();
    } else if (!ui.answerText.value.trim()) {
      setStatus(ui.flowStatus, getCopy().repeat, true);
    }
  }

  async function togglePause() {
    if (!recording || !mediaRecorder) return;
    try {
      if (!paused && mediaRecorder.state === "recording") {
        mediaRecorder.pause(); paused = true;
        try { recognition?.stop(); } catch {}
        ui.pauseVoice.textContent = "Resume"; ui.microphoneStatus.textContent = "Recording paused.";
      } else if (paused && mediaRecorder.state === "paused") {
        mediaRecorder.resume(); paused = false;
        ui.pauseVoice.textContent = "Pause"; ui.microphoneStatus.textContent = "Listening…";
        const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
        if (SpeechRecognition) { try { recognition = new SpeechRecognition(); recognition.lang = getRecognitionLanguage(); recognition.interimResults = true; recognition.onresult = (event) => { for (let i=event.resultIndex;i<event.results.length;i++) if(event.results[i].isFinal) lastSpoken = (lastSpoken+" "+event.results[i][0].transcript).trim(); }; recognition.start(); } catch {} }
      }
    } catch { toast("Pause is not supported by this browser."); }
  }

  function localEmergencyCheck(text) {
    const source = String(text || "").toLowerCase();
    const patterns = [
      /chest pain|pain in (my )?chest|सीने में दर्द|छाती में दर्द|seene me dard|chhati mein dard/,
      /severe(ly)? (difficulty|trouble) breathing|cannot breathe|can't breathe|gasping|सांस नहीं आ रही|सांस लेने में बहुत दिक्कत|saans nahi aa rahi/,
      /face droop(?:ed)?|one side (weak|numb)|slurred speech|speech is slurred|sudden weakness|चेहरा टेढ़ा|बोलने में अचानक दिक्कत|एक तरफ कमजोरी/,
      /unconscious|not responding|not waking up|बेहोश|होश नहीं|behosh|hosh nahi/,
      /seizure|convulsion|fits|दौरा पड़|दौरे पड़|mirgi ka daura|daura pad/,
      /throat (is )?swelling|tongue swelling|severe allergic|anaphylaxis|गला सूज|जीभ सूज|allergy se saans/,
      /uncontrolled bleeding|bleeding (?:will not|won't) stop|bleeding is not stopping|बहुत खून बह|खून बंद नहीं|bahut khoon beh|khoon band nahi/
    ];
    if (!patterns.some((pattern) => pattern.test(source))) return { emergency: false };
    return { emergency: true, title: "Possible emergency — get medical help now", message: "Your words include a possible emergency warning sign. This app cannot assess or diagnose it. Call 112 or 108 in India now, or ask someone nearby to contact emergency services and take you to the nearest emergency department. Do not delay for this app.", categories: ["possible-emergency"], numbers: ["112", "108"] };
  }

  async function triageText(text) {
    if (!text || !currentUser) return { emergency: false };
    const localResult = localEmergencyCheck(text);
    try {
      const serverResult = await api("/api/triage", { method: "POST", body: JSON.stringify({ text }) });
      return serverResult?.emergency ? serverResult : (localResult.emergency ? localResult : serverResult);
    } catch {
      // Fail closed: never let the voice model answer a symptom turn if the backend safety check failed.
      return localResult.emergency ? localResult : { emergency: false, safety_unavailable: true };
    }
  }

  function showEmergency(result) {
    if (!result?.emergency) return false;
    $("#emergencyTitle").textContent = getCopy().emergencyTitle;
    $("#emergencyMessage").textContent = getCopy().emergencyMessage;
    ui.emergency.hidden = false;
    ui.summary.hidden = true;
    ui.microphoneStatus.textContent = "Safety alert displayed. Please get medical help now.";
    speakLocal(getCopy().emergencyMessage);
    return true;
  }

  async function handleAnswer(value, skip = false) {
    const clean = skip ? "Not reported" : value.trim();
    if (!clean) { setStatus(ui.flowStatus, "Please enter an answer or choose Not reported / Skip.", true); return; }
    if (currentStep === 0 && clean === "Not reported") { setStatus(ui.flowStatus, "Please describe the main concern, or leave this flow and seek help from a healthcare professional.", true); return; }
    answers[currentStep] = clean;
    addMessage("user", clean);
    const safety = await triageText(clean);
    if (safety.safety_unavailable) { setStatus(ui.flowStatus, "Safety check is unavailable. Please check your connection and try again; the AI will not respond to this symptom turn yet.", true); return; }
    if (showEmergency(safety)) {
      ui.flowPanel.hidden = true;
      addMessage("assistant", safety.message || "Please seek immediate medical help.");
      return;
    }
    if (currentStep < 3) {
      currentStep++;
      updateFlowQuestion();
      setStatus(ui.flowStatus, getCopy().thank);
      addMessage("assistant", getCopy().questions[currentStep]);
      if ($("#voiceProcessingConsent").checked) {
        await speak(getCopy().questions[currentStep]);
        await startRecording();
      }
      return;
    }
    await createSummaryDraft();
  }

  async function createSummaryDraft() {
    const data = { symptoms: answers[0] || "Not reported", duration: answers[1] || "Not reported", severity: answers[2] || "Not reported", other_details: answers[3] || "Not reported", language: currentLanguage, ai_processing_consent: false };
    const safety = await triageText(Object.values(data).join(" "));
    if (safety.safety_unavailable) { setStatus(ui.flowStatus, "Safety check is unavailable. Please reconnect before creating a summary.", true); return; }
    if (showEmergency(safety)) { ui.flowPanel.hidden = true; return; }
    setStatus(ui.flowStatus, "Preparing your summary…");
    try {
      let drafted;
      try {
        const response = await api("/api/summary/draft", { method: "POST", body: JSON.stringify(data) });
        if (showEmergency(response.triage)) { ui.flowPanel.hidden = true; return; }
        drafted = response.summary;
      } catch (error) {
        if (navigator.onLine && !(error instanceof TypeError)) throw error;
        // Offline fallback is deterministic: it copies user answers and adds no clinical facts.
        drafted = { ...data, summary_text: `Reported concern: ${data.symptoms}. Duration: ${data.duration}. Severity: ${data.severity}. Other details: ${data.other_details}.`, ai_used: false, safety_note: "Offline draft from the user's own words; not a diagnosis." };
        setStatus(ui.flowStatus, "Offline mode: summary created from your exact answers. It will be encrypted on this device if you save now.");
      }
      summaryDraft = drafted;
      renderSummary(summaryDraft);
      ui.summary.hidden = false;
      ui.flowPanel.hidden = true;
      addMessage("assistant", "Your summary is ready to review. Please correct anything that is not accurate before saving.");
      speak("Your health summary is ready. Please review each detail before saving.");
      ui.summary.scrollIntoView({ behavior: "smooth", block: "start" });
    } catch (error) { setStatus(ui.flowStatus, error.message, true); }
  }

  function renderSummary(data) {
    $("#sumSymptoms").value = data.symptoms || "Not reported";
    $("#sumDuration").value = data.duration || "Not reported";
    $("#sumSeverity").value = data.severity || "Not reported";
    $("#sumOther").value = data.other_details || "Not reported";
  }

  function summaryFromInputs() {
    const data = {
      symptoms: $("#sumSymptoms").value.trim() || "Not reported",
      duration: $("#sumDuration").value.trim() || "Not reported",
      severity: $("#sumSeverity").value.trim() || "Not reported",
      other_details: $("#sumOther").value.trim() || "Not reported"
    };
    data.summary_text = `Reported concern: ${data.symptoms}. Duration: ${data.duration}. Severity: ${data.severity}. Other details: ${data.other_details}.`;
    return data;
  }

  async function saveSummary() {
    const summary = summaryFromInputs();
    const payload = { summary, confirmed: true };
    try {
      const saved = await api("/api/summaries", { method: "POST", body: JSON.stringify(payload) });
      setStatus(ui.summaryStatus, "Your confirmed summary has been saved securely.");
      toast("Health summary saved.");
      addMessage("assistant", "Your confirmed health summary has been saved.");
      if (realtimeConnected) {
        sendGeminiMessage("I reviewed the health summary and explicitly pressed the save button. The app confirms it has been saved. Please acknowledge this without adding medical advice.");
      }
      await loadRecords(); await loadShares();
      summaryDraft = null;
    } catch (error) {
      if (!navigator.onLine || error instanceof TypeError) {
        try {
          await queueOfflineSummary(payload);
          setStatus(ui.summaryStatus, "You are offline. Your draft is encrypted on this device and will retry when connectivity returns.");
          toast("Encrypted offline draft saved on this device.");
        } catch { setStatus(ui.summaryStatus, error.message, true); }
      } else setStatus(ui.summaryStatus, error.message, true);
    }
  }

  function showAuthMessage(message, error = false) { setStatus(ui.authMessage, message, error); }

  async function loadRecords() {
    if (!currentUser) return;
    const target = $("#recordsList"); target.replaceChildren();
    try {
      const rows = await api("/api/summaries");
      if (!rows.length) { const empty = document.createElement("div"); empty.className = "empty-state"; empty.textContent = currentUser.role === "patient" ? "No saved summaries yet. Start a voice conversation to create one." : "No patient has shared a summary with this account yet."; target.append(empty); }
      rows.forEach((record) => {
        const card = document.createElement("article"); card.className = "record-card";
        const content = document.createElement("div");
        const title = document.createElement("h3"); title.textContent = `Health summary #${record.id}`;
        const meta = document.createElement("div"); meta.className = "record-meta"; meta.textContent = record.created_at ? new Date(record.created_at).toLocaleString() : "Saved record";
        const desc = document.createElement("p"); desc.textContent = record.symptoms || "Not reported";
        const extra = document.createElement("p"); extra.textContent = `Duration: ${record.duration || "Not reported"} · Severity: ${record.severity || "Not reported"}`;
        content.append(title, meta, desc, extra);
        const actions = document.createElement("div"); actions.className = "record-actions";
        const read = document.createElement("button"); read.type = "button"; read.className = "button button-secondary"; read.textContent = "View summary";
        read.addEventListener("click", () => showRecordDetails(record)); actions.append(read);
        if (currentUser.role === "patient") {
          const del = document.createElement("button"); del.type = "button"; del.className = "button button-ghost"; del.textContent = "Delete";
          del.addEventListener("click", async () => { if (!window.confirm("Delete this health summary and its sharing permissions?")) return; try { await api(`/api/summaries/${record.id}`, { method: "DELETE" }); toast("Summary deleted."); loadRecords(); loadShares(); } catch(e) { toast(e.message); } }); actions.append(del);
        }
        card.append(content, actions); target.append(card);
      });
      if (currentUser.role === "patient") {
        const select = $("#shareSummaryId"); const previous = select.value; select.replaceChildren(new Option("Choose a saved summary", ""));
        rows.forEach((r) => select.add(new Option(`Summary #${r.id} — ${new Date(r.created_at).toLocaleDateString()}`, String(r.id))));
        if (previous) select.value = previous;
      }
    } catch (error) { const empty = document.createElement("div"); empty.className = "empty-state"; empty.textContent = error.message; target.append(empty); }
  }

  function showRecordDetails(record) {
    const details = `What was reported: ${record.symptoms}\nDuration: ${record.duration}\nSeverity: ${record.severity}\nOther details: ${record.other_details}\n\nThis is a record of the patient's report, not a diagnosis.`;
    window.alert(details);
  }

  async function loadShares() {
    if (!currentUser || currentUser.role !== "patient") return;
    const target = $("#shareList"); target.replaceChildren();
    try {
      const shares = await api("/api/shares");
      if (!shares.length) { const p = document.createElement("p"); p.className = "muted"; p.textContent = "No sharing permissions yet."; target.append(p); return; }
      shares.forEach((share) => {
        const row = document.createElement("div"); row.className = "share-row";
        const info = document.createElement("div");
        const email = document.createElement("strong"); email.textContent = share.recipient_email;
        const small = document.createElement("small"); small.textContent = `Summary #${share.summary_id} · ${share.role} · ${share.active ? "Active" : "Revoked"}`;
        info.append(email, small); row.append(info);
        if (share.active) { const revoke = document.createElement("button"); revoke.type = "button"; revoke.className = "button button-ghost"; revoke.textContent = "Revoke"; revoke.addEventListener("click", async () => { try { await api(`/api/shares/${share.id}`, { method: "DELETE" }); loadShares(); toast("Access revoked."); } catch(e) { toast(e.message); } }); row.append(revoke); }
        target.append(row);
      });
    } catch (error) { target.textContent = error.message; }
  }

  async function loadPrescriptions() {
    if (!currentUser || currentUser.role !== "patient") return;
    try {
      const rows = await api("/api/prescriptions");
      const select = $("#reminderPrescriptionId"); select.replaceChildren(new Option(rows.length ? "Choose prescription" : "Upload a prescription first", ""));
      rows.forEach((item) => select.add(new Option(`#${item.id} — ${item.original_name}`, String(item.id))));
    } catch {}
  }

  async function loadReminders() {
    if (!currentUser || currentUser.role !== "patient") return;
    const target = $("#remindersList"); target.replaceChildren();
    try {
      const rows = await api("/api/reminders");
      if (!rows.length) { const empty = document.createElement("div"); empty.className = "empty-state"; empty.textContent = "No reminders created."; target.append(empty); return; }
      rows.forEach((r) => {
        const card = document.createElement("div"); card.className = "record-card";
        const details = document.createElement("div"); const title = document.createElement("h3"); title.textContent = r.medication_name;
        const dose = document.createElement("p"); dose.textContent = `Dose: ${r.dosage} · Times: ${r.times.join(", ")}`;
        const note = document.createElement("p"); note.textContent = r.instructions || "Not reported";
        details.append(title, dose, note);
        const button = document.createElement("button"); button.className = "button button-ghost"; button.textContent = "Remove"; button.type = "button";
        button.addEventListener("click", async () => { try { await api(`/api/reminders/${r.id}`, { method: "DELETE" }); loadReminders(); } catch(e) { toast(e.message); } });
        card.append(details, button); target.append(card);
      });
    } catch (error) { const empty = document.createElement("div"); empty.className = "empty-state"; empty.textContent = error.message; target.append(empty); }
  }

  async function findNearby() {
    const status = $("#facilityStatus"); const target = $("#facilityList"); target.replaceChildren();
    if (!navigator.geolocation) { setStatus(status, "This browser does not provide location access. You can try on a supported mobile browser.", true); return; }
    setStatus(status, "Waiting for your permission to access location…");
    navigator.geolocation.getCurrentPosition(async (position) => {
      setStatus(status, "Looking for nearby hospitals, clinics and pharmacies…");
      try {
        const params = new URLSearchParams({ latitude: position.coords.latitude, longitude: position.coords.longitude, radius_m: 10000 });
        const result = await api(`/api/facilities?${params.toString()}`);
        if (!result.facilities.length) { setStatus(status, "No facilities were found in this OpenStreetMap search area. Try a larger radius later."); return; }
        result.facilities.forEach((facility) => {
          const card = document.createElement("article"); card.className = "facility-card";
          const type = document.createElement("div"); type.className = "facility-type"; type.textContent = facility.type;
          const name = document.createElement("h3"); name.textContent = facility.name;
          const address = document.createElement("p"); address.textContent = facility.address || "Address not listed";
          const link = document.createElement("a"); link.href = facility.map_url; link.target = "_blank"; link.rel = "noopener"; link.textContent = "Open map ↗";
          card.append(type, name, address, link); target.append(card);
        });
        setStatus(status, `${result.facilities.length} results from ${result.source}. Location not saved.`);
      } catch (error) { setStatus(status, error.message, true); }
    }, () => setStatus(status, "Location permission was not granted. Enable location only when you are comfortable, then try again.", true), { enableHighAccuracy: false, timeout: 12000, maximumAge: 120000 });
  }

  async function uploadPrescription(event) {
    event.preventDefault();
    const file = $("#prescriptionFile").files[0]; if (!file) return;
    const form = new FormData(); form.append("file", file);
    if (!(document.getElementById("prescriptionAiConsent")?.checked)) {
      setStatus($("#prescriptionStatus"), "Please agree to Gemini AI processing before uploading this prescription.", true);
      return;
    }
    form.append("ai_processing_consent", "true");
    setStatus($("#prescriptionStatus"), "Sending securely to Gemini AI for visual reading…");
    try {
      const result = await api("/api/prescriptions/upload", { method: "POST", body: form });
      activePrescriptionId = result.id;
      $("#prescriptionAnalysis").value = result.ai_analysis_text || "AI could not prepare a reliable reading. Please check the original with a qualified healthcare professional.";
      $("#prescriptionAnalysisMeta").textContent = `File #${result.id} · Gemini AI · Manual verification required.`;
      setStatus($("#prescriptionStatus"), result.notice);
      await loadPrescriptions(); $("#reminderPrescriptionId").value = String(result.id);
      addMessage("assistant", "Prescription read with Gemini AI. Please compare each medicine detail with the original before creating any reminder.");
    } catch (error) { setStatus($("#prescriptionStatus"), error.message, true); }
  }

  async function createReminder(event) {
    event.preventDefault();
    const times = $("#medicineTimes").value.split(",").map((x) => x.trim()).filter(Boolean);
    try {
      const result = await api("/api/reminders", { method: "POST", body: JSON.stringify({
        prescription_id: Number($("#reminderPrescriptionId").value), medication_name: $("#medicineName").value,
        dosage: $("#medicineDosage").value, instructions: $("#medicineInstructions").value || "Not reported",
        times, confirmed_from_prescription: $("#medicineConfirmed").checked
      }) });
      setStatus($("#reminderFormStatus"), "Reminder saved. It will alert while this app is open.");
      $("#reminderForm").reset(); loadReminders();
      addMessage("assistant", `Reminder saved for ${result.medication_name}, at ${result.times.join(", ")}.`);
    } catch (error) { setStatus($("#reminderFormStatus"), error.message, true); }
  }

  function speakLocal(text) {
    if (!text || !("speechSynthesis" in window)) return;
    window.speechSynthesis.cancel();
    const utterance = new SpeechSynthesisUtterance(text);
    utterance.lang = currentLanguage === "en-IN" ? "en-IN" : "hi-IN";
    utterance.rate = 0.92;
    window.speechSynthesis.speak(utterance);
  }

  async function speak(text) {
    if (!text) return;
    lastSpoken = text;
    // Spoken agent replies are generated by Gemini Live while the session is active.
    if (realtimeConnected && !waitingForTranscriptConfirmation) {
      sendGeminiMessage(`Please read this text aloud exactly as written, without adding medical advice: ${text}`);
      return;
    }
    speakLocal(text);
  }


  // ---- Encrypted offline draft queue (device/session scoped) ----
  function openDraftDb() {
    return new Promise((resolve, reject) => {
      const request = indexedDB.open("sehatsaathi-private-drafts", 1);
      request.onupgradeneeded = () => request.result.createObjectStore("drafts", { keyPath: "id" });
      request.onsuccess = () => resolve(request.result); request.onerror = () => reject(request.error);
    });
  }
  async function getDraftKey() {
    let raw = sessionStorage.getItem("ss-draft-key");
    if (!raw) { const bytes = crypto.getRandomValues(new Uint8Array(32)); raw = btoa(String.fromCharCode(...bytes)); sessionStorage.setItem("ss-draft-key", raw); }
    const bytes = Uint8Array.from(atob(raw), (char) => char.charCodeAt(0));
    return crypto.subtle.importKey("raw", bytes, "AES-GCM", false, ["encrypt", "decrypt"]);
  }
  async function queueOfflineSummary(payload) {
    const key = await getDraftKey(); const iv = crypto.getRandomValues(new Uint8Array(12));
    const encrypted = await crypto.subtle.encrypt({ name: "AES-GCM", iv }, key, new TextEncoder().encode(JSON.stringify(payload)));
    const db = await openDraftDb();
    await new Promise((resolve, reject) => { const tx = db.transaction("drafts", "readwrite"); tx.objectStore("drafts").put({ id: `${Date.now()}-${crypto.randomUUID()}`, iv: Array.from(iv), data: Array.from(new Uint8Array(encrypted)), userId: currentUser.id }); tx.oncomplete = resolve; tx.onerror = () => reject(tx.error); });
    db.close();
  }
  async function readDrafts() {
    const db = await openDraftDb();
    const rows = await new Promise((resolve, reject) => { const req = db.transaction("drafts").objectStore("drafts").getAll(); req.onsuccess = () => resolve(req.result || []); req.onerror = () => reject(req.error); });
    db.close(); return rows;
  }
  async function deleteDraft(id) {
    const db = await openDraftDb(); await new Promise((resolve, reject) => { const tx = db.transaction("drafts", "readwrite"); tx.objectStore("drafts").delete(id); tx.oncomplete = resolve; tx.onerror = () => reject(tx.error); }); db.close();
  }
  async function retryOfflineSummaries() {
    if (!currentUser || !navigator.onLine || !window.indexedDB || !window.crypto?.subtle) return;
    try {
      await refreshCsrf();
      const key = await getDraftKey(); const rows = await readDrafts();
      for (const row of rows) {
        if (row.userId !== currentUser.id) continue;
        try {
          const clear = await crypto.subtle.decrypt({ name: "AES-GCM", iv: new Uint8Array(row.iv) }, key, new Uint8Array(row.data));
          const payload = JSON.parse(new TextDecoder().decode(clear));
          await api("/api/summaries", { method: "POST", body: JSON.stringify(payload) });
          await deleteDraft(row.id);
          toast("Your offline health summary was synced securely.");
        } catch { /* Leave encrypted item for the next online retry. */ }
      }
      await loadRecords();
    } catch { /* Offline storage may be unavailable in private browsing. */ }
  }
  async function clearOfflineDrafts() {
    try { const db = await openDraftDb(); await new Promise((resolve) => { const tx = db.transaction("drafts", "readwrite"); tx.objectStore("drafts").clear(); tx.oncomplete = resolve; }); db.close(); } catch {}
    sessionStorage.removeItem("ss-draft-key");
  }

  function reminderTick() {
    if (!currentUser || currentUser.role !== "patient" || !navigator.onLine) return;
    const now = new Date(); const hm = `${String(now.getHours()).padStart(2,"0")}:${String(now.getMinutes()).padStart(2,"0")}`;
    api("/api/reminders").then((items) => {
      items.forEach((item) => {
        if (!item.times.includes(hm)) return;
        const key = `${now.toDateString()}-${hm}-${item.id}`;
        if (reminderToastKeys.has(key)) return;
        reminderToastKeys.add(key); toast(`Medicine reminder: ${item.medication_name} — ${item.dosage}`);
        if ("Notification" in window && Notification.permission === "granted") new Notification("SehatSaathi medicine reminder", { body: `${item.medication_name} · ${item.dosage}` });
      });
    }).catch(() => {});
  }

  // ---- Interactive Sketchfab anatomy explorer ----
  const ANATOMY_MODEL_UID = "9b0b079953b840bc9a13f524b60041e4";
  const ANATOMY_NAME_RULES = [
    [/gall[ _-]*bladder|gallbladder/i, "Gallbladder"],
    [/diaphragm|diafragma/i, "Diaphragm"],
    [/brain|cerebrum|cerebellum|medulla/i, "Brain"],
    [/heart|cardiac/i, "Heart"],
    [/lung|pulmonary/i, "Lungs"],
    [/liver|hepatic/i, "Liver"],
    [/digestive|stomach|intestin|duodenum|colon|gut/i, "Digestive system"],
    [/urinary|kidney|renal|ur[ae]ter|bladder/i, "Urinary system"],
    [/circulatory|artery|arteries|vein|vascular|blood vessel/i, "Circulatory system"],
    [/skeleton|bone|skull|spine|vertebra|ribcage|pelvis/i, "Skeleton and bones"],
    [/muscle|muscular|biceps|triceps/i, "Muscular system"],
    [/eye|eyeball|retina|optic/i, "Eyes"],
    [/skin|dermis|epidermis/i, "Skin"]
  ];

  function setAnatomyStatus(text, state = "") {
    const node = $("#anatomyStatus");
    if (!node) return;
    node.textContent = text;
    node.className = `anatomy-status ${state}`.trim();
  }

  function getAnatomyNodePath(instanceId) {
    let node = anatomyNodesById.get(Number(instanceId));
    const names = [];
    const visited = new Set();
    for (let depth = 0; node && depth < 8; depth++) {
      const key = Number(node.instanceID);
      if (visited.has(key)) break;
      visited.add(key);
      if (node.name) names.push(String(node.name));
      const parentId = node.parentID ?? node.parentId ?? node.parent_id;
      node = parentId == null ? null : anatomyNodesById.get(Number(parentId));
    }
    return names.reverse().join(" / ");
  }

  function resolveAnatomySelection(info) {
    const nodePath = info?.instanceID != null ? getAnatomyNodePath(info.instanceID) : "";
    const materialName = String(info?.material?.name || "");
    const combined = `${nodePath} ${materialName}`.trim();
    for (const [pattern, label] of ANATOMY_NAME_RULES) {
      if (pattern.test(combined)) return { label, modelLabel: nodePath || materialName || `model part ${info.instanceID}`, identified: true };
    }
    const fallback = nodePath || materialName || (info?.instanceID != null ? `model part ${info.instanceID}` : "unidentified model part");
    return { label: fallback, modelLabel: fallback, identified: false };
  }

  function anatomyQuestionFor(selection) {
    const label = String(selection.label || "selected body part").slice(0, 160);
    const modelLabel = String(selection.modelLabel || label).slice(0, 240);
    if (selection.identified) {
      return `I selected ${label} in the SehatSaathi 3D human anatomy model. Please explain this structure in my currently selected language using simple, age-appropriate educational language: what it is, where it is generally located, its main function, and one useful fact. Keep it brief and speak the answer aloud. This is general anatomy education only, not a diagnosis or personal medical advice. Do not infer anything about my health.`;
    }
    return `I clicked a part in the 3D human anatomy model, but the model object label is "${modelLabel}" and it is not clearly mapped to an anatomical structure. Do not guess what it is. Tell me that the model label is unclear, then ask me to choose one of the labeled anatomy buttons or say the body part name. Reply in my currently selected language and speak aloud. This is educational only, not a diagnosis.`;
  }

  function askAboutAnatomy(selection) {
    if (!currentUser) {
      toast("Please sign in first to ask SehatSaathi about an anatomy part.");
      return;
    }
    if (currentUser.role !== "patient") {
      toast("The voice anatomy assistant is available in the patient workspace.");
      return;
    }
    if (!( $("#voiceProcessingConsent")?.checked )) {
      $("#anatomyStatusMessage").textContent = "Enable voice-processing consent and start the microphone before asking the AI.";
      toast("Please enable voice-processing consent before sending an anatomy question to Gemini.");
      return;
    }
    const prompt = anatomyQuestionFor(selection);
    if (!realtimeConnected || !anatomyGreetingComplete) {
      pendingAnatomyPrompt = prompt;
      $("#anatomyStatusMessage").textContent = `${selection.label} selected. Tap the microphone to connect; SehatSaathi will explain it after the greeting.`;
      toast(`${selection.label} selected. Start the microphone to hear the explanation.`);
      return;
    }
    if (waitingForTranscriptConfirmation) {
      toast("Please send or discard the current voice transcript before choosing another anatomy part.");
      return;
    }
    if (agentRecognition) {
      suppressRecognitionRestart = true;
      try { agentRecognition.abort(); } catch {}
      agentRecognition = null;
    }
    void processRealtimeUserTurn(prompt);
  }

  function selectAnatomyPart(label, identified = true) {
    const selection = { label, modelLabel: label, identified };
    $("#anatomySelectedPart").textContent = label;
    document.querySelectorAll("[data-anatomy-part]").forEach((button) => {
      button.classList.toggle("selected", button.dataset.anatomyPart === label);
    });
    $("#anatomyStatusMessage").textContent = `${label} selected. Preparing an explanation…`;
    askAboutAnatomy(selection);
  }

  function initAnatomyViewer() {
    if (anatomyViewerInitialized) return;
    const frame = $("#anatomyViewer");
    if (!frame) return;
    if (!window.Sketchfab) {
      setAnatomyStatus("Viewer SDK unavailable", "error");
      $("#anatomyStatusMessage").textContent = "The Sketchfab viewer script could not load. Check your internet connection or open the model directly on Sketchfab.";
      return;
    }
    anatomyViewerInitialized = true;
    setAnatomyStatus("Connecting…");
    const client = new window.Sketchfab("1.12.1", frame);
    client.init(ANATOMY_MODEL_UID, {
      autostart: 1,
      preload: 1,
      ui_infos: 0,
      success: (api) => {
        anatomyViewerApi = api;
        api.start(() => {
          api.addEventListener("viewerready", () => {
            setAnatomyStatus("Model ready", "ready");
            $("#anatomyStatusMessage").textContent = "Model ready. Rotate it and click a visible structure to ask SehatSaathi.";
            api.getNodeMap((error, nodes) => {
              if (!error && Array.isArray(nodes)) {
                anatomyNodesById = new Map(nodes.map((node) => [Number(node.instanceID), node]));
                // Keep model labels available for troubleshooting if a mesh uses a non-anatomical name.
                console.info("SehatSaathi anatomy model nodes loaded:", nodes.map((node) => ({ id: node.instanceID, name: node.name, parentID: node.parentID })));
              }
            });
            // The supplied model is animated and high-poly; slow picking favours accurate surface selection.
            api.addEventListener("click", (info) => {
              if (!info || info.instanceID == null) return;
              const now = Date.now();
              if (now - lastAnatomyClickAt < 650) return;
              lastAnatomyClickAt = now;
              const selection = resolveAnatomySelection(info);
              $("#anatomySelectedPart").textContent = selection.label;
              document.querySelectorAll("[data-anatomy-part]").forEach((button) => {
                button.classList.toggle("selected", button.dataset.anatomyPart === selection.label);
              });
              $("#anatomyStatusMessage").textContent = selection.identified
                ? `Selected ${selection.label}. SehatSaathi will explain this part.`
                : `Selected model object: ${selection.label}. This name is not mapped to a known body structure; the AI will not guess.`;
              askAboutAnatomy(selection);
            }, { pick: "slow" });
          });
        });
      },
      error: () => {
        anatomyViewerInitialized = false;
        setAnatomyStatus("Could not load", "error");
        $("#anatomyStatusMessage").textContent = "Sketchfab could not load this model. Please check internet access or open the model on Sketchfab.";
      }
    });
  }

  // ---- Gemini Live voice agent ----
  function setAgentState(label, stateClass = "") {
    const node = $("#agentConnectionState");
    if (!node) return;
    node.textContent = label;
    node.className = `agent-state ${stateClass}`.trim();
  }

  function appendAgentLine(role, text) {
    if (!text) return;
    const target = $("#agentLiveTranscript");
    if (!target) return;
    const empty = target.querySelector(".agent-transcript-empty");
    if (empty) empty.remove();
    const line = document.createElement("div");
    line.className = `agent-line ${role === "user" ? "user" : "assistant"}`;
    const label = document.createElement("span");
    label.className = "agent-label";
    label.textContent = role === "user" ? "You said" : "SehatSaathi AI";
    const body = document.createElement("span");
    body.textContent = text;
    line.append(label, body);
    target.append(line);
    target.scrollTop = target.scrollHeight;
  }

  function sendGeminiMessage(text) {
    if (!text || !geminiSocket || geminiSocket.readyState !== WebSocket.OPEN) return false;
    geminiSocket.send(JSON.stringify({ type: "message", text: String(text).slice(0, 3000) }));
    return true;
  }

  function ensureAudioContext() {
    if (!audioContext) {
      const AudioContextClass = window.AudioContext || window.webkitAudioContext;
      if (!AudioContextClass) throw new Error("Audio playback is not supported in this browser.");
      audioContext = new AudioContextClass({ sampleRate: 24000 });
    }
    if (audioContext.state === "suspended") audioContext.resume().catch(() => {});
    return audioContext;
  }

  function playGeminiAudio(arrayBuffer) {
    try {
      const context = ensureAudioContext();
      const view = new DataView(arrayBuffer);
      const sampleCount = Math.floor(arrayBuffer.byteLength / 2);
      if (!sampleCount) return;
      const pcm = new Float32Array(sampleCount);
      for (let i = 0; i < sampleCount; i++) pcm[i] = view.getInt16(i * 2, true) / 32768;
      const audioBuffer = context.createBuffer(1, pcm.length, 24000);
      audioBuffer.copyToChannel(pcm, 0);
      const source = context.createBufferSource();
      source.buffer = audioBuffer;
      source.connect(context.destination);
      const startAt = Math.max(context.currentTime + 0.015, audioNextStart);
      source.start(startAt);
      audioNextStart = startAt + audioBuffer.duration;
    } catch (error) {
      console.warn("Gemini audio playback failed", error);
      ui.microphoneStatus.textContent = "Audio playback did not start. Check browser sound settings.";
    }
  }

  function resumeListeningAfterAudio() {
    const context = audioContext;
    const remainingMs = context ? Math.max(0, (audioNextStart - context.currentTime) * 1000) : 0;
    window.setTimeout(() => {
      if (realtimeConnected && !realtimePaused && !waitingForTranscriptConfirmation) startAgentRecognition();
    }, remainingMs + 220);
  }

  function showTranscriptForConfirmation(text) {
    const transcript = String(text || "").trim();
    if (!transcript || waitingForTranscriptConfirmation) return;
    waitingForTranscriptConfirmation = true;
    $("#recognizedText").value = transcript;
    $("#transcriptReview").hidden = false;
    $("#confirmTranscriptBtn").textContent = "Send now";
    $("#transcriptReviewHint").textContent = "I heard: “" + transcript + "”. It will be sent automatically in 2.5 seconds. Edit the text to stop auto-send and correct it.";
    ui.microphoneStatus.textContent = "I heard your words. Sending them to SehatSaathi…";
    setAgentState("Transcript ready", "listening");
    window.clearTimeout(autoSendTranscriptTimer);
    autoSendTranscriptTimer = window.setTimeout(() => {
      if (waitingForTranscriptConfirmation && $("#recognizedText").value.trim() === transcript) {
        void confirmRecognizedTranscript();
      }
    }, 2500);
  }

  function startAgentRecognition() {
    if (!realtimeConnected || realtimePaused || waitingForTranscriptConfirmation || agentRecognition) return;
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (!SpeechRecognition) {
      ui.microphoneStatus.textContent = "Speech recognition is unavailable in this browser. You can type a message below; Gemini will reply by voice.";
      setAgentState("Voice input unavailable", "");
      return;
    }

    let finalText = "";
    let recognitionError = "";
    try {
      agentRecognition = new SpeechRecognition();
      agentRecognition.lang = currentLanguage === "en-IN" ? "en-IN" : "hi-IN";
      agentRecognition.continuous = false;
      agentRecognition.interimResults = true;
      agentRecognition.maxAlternatives = 1;
      agentRecognition.onstart = () => {
        ui.microphoneStatus.textContent = "Listening… Aap boliye.";
        setAgentState("Listening…", "listening");
      };
      agentRecognition.onresult = (event) => {
        let interim = "";
        for (let i = event.resultIndex; i < event.results.length; i++) {
          const spoken = event.results[i][0]?.transcript || "";
          if (event.results[i].isFinal) finalText += `${spoken} `;
          else interim += spoken;
        }
        ui.microphoneStatus.textContent = interim ? `Listening: ${interim}` : "Speech recognized. Preparing transcript for review…";
      };
      agentRecognition.onerror = (event) => {
        recognitionError = event.error || "recognition-error";
      };
      agentRecognition.onend = () => {
        agentRecognition = null;
        if (suppressRecognitionRestart) { suppressRecognitionRestart = false; return; }
        if (!realtimeConnected || realtimePaused || waitingForTranscriptConfirmation) return;
        if (finalText.trim()) {
          showTranscriptForConfirmation(finalText);
        } else if (recognitionError && !["no-speech", "aborted"].includes(recognitionError)) {
          ui.microphoneStatus.textContent = "Microphone recognition had a problem. You can try again or type below.";
          setAgentState("Try speaking again", "");
        } else {
          window.setTimeout(() => startAgentRecognition(), 350);
        }
      };
      agentRecognition.start();
    } catch (error) {
      agentRecognition = null;
      ui.microphoneStatus.textContent = "Could not start browser speech recognition. Please type a message or check microphone permission.";
      setAgentState("Microphone unavailable", "");
    }
  }

  async function connectRealtimeAgent() {
    if (!currentUser || currentUser.role !== "patient" || realtimeConnected) return;
    if (!$("#voiceProcessingConsent").checked) {
      toast("Please give consent before sending confirmed transcripts to Gemini.");
      return;
    }

    ui.startVoice.disabled = true;
    ui.microphoneStatus.textContent = "Connecting securely to Gemini Live…";
    setAgentState("Connecting…", "listening");
    try {
      // Create/resume the audio context directly from the user's click so
      // mobile browsers do not block Gemini's spoken response as autoplay.
      ensureAudioContext();
      const protocol = window.location.protocol === "https:" ? "wss:" : "ws:";
      geminiSocket = new WebSocket(`${protocol}//${window.location.host}/ws/gemini`);
      geminiSocket.binaryType = "arraybuffer";
      geminiSocket.addEventListener("open", () => {
        geminiSocket.send(JSON.stringify({
          type: "auth",
          csrf_token: csrfToken,
          provider_consent: true,
          language: currentLanguage
        }));
      });
      geminiSocket.addEventListener("message", (event) => {
        if (event.data instanceof ArrayBuffer) {
          playGeminiAudio(event.data);
          return;
        }
        if (event.data instanceof Blob) {
          event.data.arrayBuffer().then(playGeminiAudio);
          return;
        }
        let message;
        try { message = JSON.parse(event.data); } catch { return; }
        if (message.type === "ready") {
          realtimeConnected = true;
          realtimePaused = false;
          anatomyGreetingComplete = false;
          ui.startVoice.disabled = false;
          ui.startVoice.classList.add("recording");
          ui.startVoice.setAttribute("aria-label", "End SehatSaathi voice conversation");
          ui.pauseVoice.disabled = false;
          ui.stopVoice.disabled = false;
          ui.pauseVoice.textContent = "Pause microphone";
          ui.microphoneStatus.textContent = "Gemini connected. SehatSaathi is greeting you…";
          $("#micLabel").textContent = "Gemini voice agent connected";
          $("#sendVoiceTextBtn").disabled = false;
          setAgentState("Connected · Gemini Live", "connected");
        } else if (message.type === "message_received") {
          ui.microphoneStatus.textContent = "I heard you. Gemini is preparing a voice response…";
          setAgentState("Thinking & speaking…", "connected");
        } else if (message.type === "message_error") {
          ui.microphoneStatus.textContent = message.message || "I could not process that message. Please try again.";
          setAgentState("Reply failed", "listening");
          toast(message.message || "Gemini did not process that message.");
          if (!realtimePaused) window.setTimeout(() => startAgentRecognition(), 900);
        } else if (message.type === "navigate_feature") {
          const sectionMap = { records: "recordsSection", sharing: "shareSection", prescriptions: "prescriptionsSection", reminders: "remindersSection", nearby_care: "facilitiesSection" };
          if (sectionMap[message.feature]) showSection(sectionMap[message.feature]);
        } else if (message.type === "location_required") {
          requestAgentLocation();
        } else if (message.type === "feature_data" && message.feature === "nearby_care") {
          renderAgentFacilityResults(message.data);
        } else if (message.type === "feature_refresh") {
          if (message.feature === "sharing") { loadShares(); loadRecords(); }
          if (message.feature === "reminders") loadReminders();
        } else if (message.type === "summary_draft_ready") {
          summaryDraft = message.summary || null;
          if (summaryDraft) {
            renderSummary(summaryDraft);
            ui.summary.hidden = false;
            ui.summary.scrollIntoView({ behavior: "smooth", block: "start" });
          }
        } else if (message.type === "summary_saved") {
          loadRecords();
          if (ui.summaryStatus) setStatus(ui.summaryStatus, "Your health summary was saved after your spoken confirmation.");
          toast("Your health summary was saved.");
        } else if (message.type === "tool_result") {
          const result = message.result || {};
          if (result.ok === false && result.message) {
            ui.microphoneStatus.textContent = result.message;
          }
        } else if (message.type === "assistant_transcript") {
          const spokenText = String(message.text || "").trim();
          if (spokenText) {
            appendAgentLine("assistant", spokenText);
            addMessage("assistant", spokenText, true);
          }
        } else if (message.type === "turn_complete") {
          anatomyGreetingComplete = true;
          ui.microphoneStatus.textContent = realtimePaused ? "Microphone paused." : "Aap bol sakte hain. Main sun raha hoon.";
          setAgentState(realtimePaused ? "Paused" : "Connected · Gemini Live", realtimePaused ? "" : "connected");
          if (pendingAnatomyPrompt && !realtimePaused) {
            const queuedPrompt = pendingAnatomyPrompt;
            pendingAnatomyPrompt = "";
            window.setTimeout(() => { void processRealtimeUserTurn(queuedPrompt); }, 250);
          } else {
            resumeListeningAfterAudio();
          }
        } else if (message.type === "emergency") {
          showEmergency(message.triage || { emergency: true });
          addMessage("assistant", getCopy().emergencyMessage);
          stopRealtimeAgent(false, "Possible emergency warning shown. Please get medical help now.");
        } else if (message.type === "error") {
          ui.microphoneStatus.textContent = message.message || "Gemini voice agent error.";
          setAgentState("Connection error", "");
          toast(message.message || "Could not start Gemini voice agent.");
          stopRealtimeAgent(false, message.message || "Gemini connection failed.");
        }
      });
      geminiSocket.addEventListener("close", () => {
        if (realtimeConnected) stopRealtimeAgent(false, "Gemini voice connection closed.");
      });
      geminiSocket.addEventListener("error", () => {
        ui.microphoneStatus.textContent = "Could not reach the Gemini voice server. Check the server and internet connection.";
      });
    } catch (error) {
      stopRealtimeAgent(false, error.message || "Could not start the Gemini voice agent.");
      ui.startVoice.disabled = false;
      toast(error.message || "Could not start Gemini voice agent.");
    }
  }

  async function processRealtimeUserTurn(text) {
    const confirmedText = String(text || "").trim();
    if (!confirmedText || !realtimeConnected) return;
    latestUserTranscript = confirmedText;
    realtimeUserTurns.push(confirmedText);
    if (realtimeUserTurns.length > 50) realtimeUserTurns = realtimeUserTurns.slice(-50);
    appendAgentLine("user", confirmedText);
    addMessage("user", confirmedText);
    ui.microphoneStatus.textContent = "Safety check chal raha hai…";
    setAgentState("Checking…", "listening");

    // The UI check improves feedback; the WebSocket server repeats this check before Gemini receives text.
    const safety = await triageText(confirmedText);
    if (safety.safety_unavailable) {
      $("#voiceTextInput").value = confirmedText;
      ui.microphoneStatus.textContent = "Safety check server is unavailable. Gemini will not receive this message. Reconnect and try again.";
      setAgentState("Safety check unavailable", "listening");
      return;
    }
    if (showEmergency(safety)) {
      addMessage("assistant", getCopy().emergencyMessage);
      stopRealtimeAgent(false, "Emergency warning shown. Voice session stopped.");
      return;
    }

    ui.microphoneStatus.textContent = "SehatSaathi Gemini se jawab le raha hai…";
    setAgentState("Thinking & speaking…", "connected");
    if (!sendGeminiMessage(confirmedText)) {
      ui.microphoneStatus.textContent = "Your words could not be sent. The voice connection may have closed; please reconnect and try again.";
      setAgentState("Message not sent", "listening");
      return;
    }
    ui.microphoneStatus.textContent = "Your words reached SehatSaathi. Gemini is preparing a spoken reply…";
  }

  function renderAgentFacilityResults(data) {
    const target = $("#facilityList");
    const status = $("#facilityStatus");
    if (!target || !data) return;
    target.replaceChildren();
    const facilities = Array.isArray(data.facilities) ? data.facilities : [];
    facilities.forEach((facility) => {
      const card = document.createElement("article"); card.className = "facility-card";
      const type = document.createElement("div"); type.className = "facility-type"; type.textContent = facility.type || "Healthcare facility";
      const name = document.createElement("h3"); name.textContent = facility.name || "Unnamed facility";
      const address = document.createElement("p"); address.textContent = facility.address || "Address not listed";
      card.append(type, name, address);
      if (facility.map_url) {
        const link = document.createElement("a"); link.href = facility.map_url; link.target = "_blank"; link.rel = "noopener"; link.textContent = "Open map ↗"; card.append(link);
      }
      target.append(card);
    });
    if (status) setStatus(status, facilities.length ? `${facilities.length} nearby results. Location was not saved.` : "No facilities were returned for this search area.", !facilities.length);
  }

  function requestAgentLocation() {
    if (!geminiSocket || geminiSocket.readyState !== WebSocket.OPEN) return;
    showSection("facilitiesSection");
    const status = $("#facilityStatus");
    if (!navigator.geolocation) {
      geminiSocket.send(JSON.stringify({ type: "location_error", message: "This browser does not support location access." }));
      return;
    }
    setStatus(status, "Your browser will ask permission to use your current location. Location is not saved.");
    navigator.geolocation.getCurrentPosition((position) => {
      if (!geminiSocket || geminiSocket.readyState !== WebSocket.OPEN) return;
      geminiSocket.send(JSON.stringify({
        type: "location",
        latitude: position.coords.latitude,
        longitude: position.coords.longitude
      }));
      setStatus(status, "Searching nearby hospitals and clinics…");
    }, (error) => {
      const message = error.code === 1 ? "Location permission was denied." : "Could not read your location. Please try the nearby-care button.";
      if (geminiSocket && geminiSocket.readyState === WebSocket.OPEN) geminiSocket.send(JSON.stringify({ type: "location_error", message }));
      setStatus(status, message, true);
    }, { enableHighAccuracy: false, timeout: 15000, maximumAge: 120000 });
  }

  function stopRealtimeAgent(updateStatus = true, message = "Voice conversation ended.") {
    window.clearTimeout(autoSendTranscriptTimer);
    autoSendTranscriptTimer = null;
    realtimeConnected = false;
    realtimePaused = false;
    anatomyGreetingComplete = false;
    pendingAnatomyPrompt = "";
    waitingForTranscriptConfirmation = false;
    try { agentRecognition?.stop(); } catch {}
    agentRecognition = null;
    $("#transcriptReview") && ($("#transcriptReview").hidden = true);
    try { geminiSocket?.send(JSON.stringify({ type: "end" })); } catch {}
    try { geminiSocket?.close(); } catch {}
    geminiSocket = null;
    if (audioContext) {
      try { audioContext.close(); } catch {}
      audioContext = null;
    }
    audioNextStart = 0;
    ui.startVoice?.classList.remove("recording");
    ui.startVoice?.setAttribute("aria-label", "Start SehatSaathi live voice agent");
    if (ui.startVoice) ui.startVoice.disabled = currentUser?.role !== "patient";
    if (ui.pauseVoice) { ui.pauseVoice.disabled = true; ui.pauseVoice.textContent = "Pause microphone"; }
    if (ui.stopVoice) ui.stopVoice.disabled = true;
    if ($("#sendVoiceTextBtn")) $("#sendVoiceTextBtn").disabled = true;
    if ($("#micLabel")) $("#micLabel").textContent = "Tap to talk to SehatSaathi";
    if (updateStatus && ui.microphoneStatus) ui.microphoneStatus.textContent = message;
    setAgentState("Not connected");
  }

  function toggleRealtimePause() {
    if (!realtimeConnected || waitingForTranscriptConfirmation) return;
    realtimePaused = !realtimePaused;
    if (realtimePaused) {
      try { agentRecognition?.stop(); } catch {}
      agentRecognition = null;
      ui.pauseVoice.textContent = "Resume microphone";
      ui.microphoneStatus.textContent = "Microphone paused. Resume when you are ready.";
    } else {
      ui.pauseVoice.textContent = "Pause microphone";
      startAgentRecognition();
    }
    setAgentState(realtimePaused ? "Paused" : "Connected · Gemini Live", realtimePaused ? "" : "connected");
  }

  async function confirmRecognizedTranscript() {
    if (!waitingForTranscriptConfirmation || !realtimeConnected) return;
    window.clearTimeout(autoSendTranscriptTimer);
    autoSendTranscriptTimer = null;
    const corrected = $("#recognizedText").value.trim();
    if (!corrected) { $("#transcriptReviewHint").textContent = "Please correct the text or choose Speak again."; return; }
    waitingForTranscriptConfirmation = false;
    $("#transcriptReview").hidden = true;
    $("#transcriptReviewHint").textContent = "";
    await processRealtimeUserTurn(corrected);
  }

  function discardRecognizedTranscript() {
    window.clearTimeout(autoSendTranscriptTimer);
    autoSendTranscriptTimer = null;
    waitingForTranscriptConfirmation = false;
    $("#transcriptReview").hidden = true;
    $("#recognizedText").value = "";
    $("#transcriptReviewHint").textContent = "Please speak again. Gemini will wait until you confirm the transcript.";
    ui.microphoneStatus.textContent = "Aap dobara bol sakte hain. Main sun raha hoon.";
    setAgentState("Listening", "listening");
    if (realtimeConnected && !realtimePaused) startAgentRecognition();
  }

  async function sendTypedVoiceMessage(event) {
    event.preventDefault();
    const input = $("#voiceTextInput");
    const text = input.value.trim();
    if (!text || !realtimeConnected) return;
    if (waitingForTranscriptConfirmation) discardRecognizedTranscript();
    input.value = "";
    await processRealtimeUserTurn(text);
  }


  // ---- Events ----
  $("#loginTab").addEventListener("click", () => { $("#loginTab").classList.add("active"); $("#registerTab").classList.remove("active"); ui.loginForm.hidden = false; ui.registerForm.hidden = true; showAuthMessage(""); });
  $("#registerTab").addEventListener("click", () => { $("#registerTab").classList.add("active"); $("#loginTab").classList.remove("active"); ui.loginForm.hidden = true; ui.registerForm.hidden = false; showAuthMessage(""); });
  ui.loginForm.addEventListener("submit", async (event) => {
    event.preventDefault(); const form = new FormData(ui.loginForm);
    try { const user = await api("/api/login", { method: "POST", body: JSON.stringify({ email: form.get("email"), password: form.get("password") }) }); await refreshCsrf(); setAuthenticated(user); toast("Signed in successfully."); }
    catch (error) { showAuthMessage(error.message, true); }
  });
  ui.registerForm.addEventListener("submit", async (event) => {
    event.preventDefault(); const form = new FormData(ui.registerForm);
    try {
      const user = await api("/api/register", { method: "POST", body: JSON.stringify({ name: form.get("name"), email: form.get("email"), password: form.get("password"), role: form.get("role"), language: form.get("language") }) });
      await refreshCsrf(); setAuthenticated(user); toast("Your account is ready.");
    } catch (error) { showAuthMessage(error.message, true); }
  });
  ui.logout.addEventListener("click", async () => {
    if (realtimeConnected) stopRealtimeAgent(false);
    if (!window.confirm("Sign out? Encrypted offline drafts on this device will also be cleared.")) return;
    try { await api("/api/logout", { method: "POST", body: "{}" }); } catch {}
    await clearOfflineDrafts(); conversation = []; currentUser = null; setUnauthenticated(); await refreshCsrf();
  });
  ui.language.addEventListener("change", () => setLanguage(ui.language.value, true));
  $("#voiceProcessingConsent").addEventListener("change", () => {
    if (!$("#voiceProcessingConsent").checked) {
      if (realtimeConnected) stopRealtimeAgent(true, "Voice consent withdrawn. The microphone is off.");
      if (recording) stopRecording();
      window.speechSynthesis?.cancel();
    }
  });
  document.querySelectorAll(".nav-item").forEach((button) => button.addEventListener("click", () => showSection(button.dataset.target)));
  document.querySelectorAll("[data-anatomy-part]").forEach((button) => {
    button.addEventListener("click", () => selectAnatomyPart(button.dataset.anatomyPart, true));
  });

  ui.startVoice.addEventListener("click", () => {
    if (!currentUser || currentUser.role !== "patient") return;
    if (realtimeConnected) stopRealtimeAgent(true, "Voice conversation ended.");
    else void connectRealtimeAgent();
  });
  ui.recordAnswer.addEventListener("click", () => recording ? stopRecording() : startRecording());
  ui.pauseVoice.addEventListener("click", toggleRealtimePause);
  ui.stopVoice.addEventListener("click", () => stopRealtimeAgent(true, "Voice conversation ended."));
  $("#voiceTextForm").addEventListener("submit", sendTypedVoiceMessage);
  $("#confirmTranscriptBtn").addEventListener("click", confirmRecognizedTranscript);
  $("#repeatTranscriptBtn").addEventListener("click", discardRecognizedTranscript);
  $("#recognizedText").addEventListener("input", () => {
    if (!waitingForTranscriptConfirmation) return;
    window.clearTimeout(autoSendTranscriptTimer);
    autoSendTranscriptTimer = null;
    $("#transcriptReviewHint").textContent = "You edited the recognized words. Auto-send is paused; press Send now when the text is correct.";
  });
  ui.confirmAnswer.addEventListener("click", () => handleAnswer(ui.answerText.value));
  ui.skipAnswer.addEventListener("click", () => handleAnswer("", true));
  ui.answerText.addEventListener("keydown", (event) => { if ((event.ctrlKey || event.metaKey) && event.key === "Enter") handleAnswer(ui.answerText.value); });
  $("#readSummaryBtn").addEventListener("click", () => { const s = summaryFromInputs(); const labels = getCopy().summaryLabels; speak(`${labels.symptoms}: ${s.symptoms}. ${labels.duration}: ${s.duration}. ${labels.severity}: ${s.severity}. ${labels.other}: ${s.other_details}.`); });
  $("#editSummaryBtn").addEventListener("click", () => { $("#sumSymptoms").focus(); toast("You can correct each summary field directly before saving."); });
  $("#saveSummaryBtn").addEventListener("click", saveSummary);
  $("#refreshRecordsBtn").addEventListener("click", loadRecords);
  $("#shareForm").addEventListener("submit", async (event) => {
    event.preventDefault();
    try { await api(`/api/summaries/${$("#shareSummaryId").value}/share`, { method: "POST", body: JSON.stringify({ recipient_email: $("#shareEmail").value, recipient_role: $("#shareRole").value, consent: $("#shareConsent").checked }) }); setStatus($("#shareStatus"), "Summary shared. You can revoke access below."); $("#shareForm").reset(); loadShares(); }
    catch (error) { setStatus($("#shareStatus"), error.message, true); }
  });
  $("#prescriptionForm").addEventListener("submit", uploadPrescription);
  $("#reminderForm").addEventListener("submit", createReminder);
  $("#refreshRemindersBtn").addEventListener("click", loadReminders);
  $("#findFacilitiesBtn").addEventListener("click", findNearby);
  $("#clearHistoryBtn").addEventListener("click", async () => {
    if (!window.confirm("Delete your saved conversation history?")) return;
    try { await api("/api/conversation", { method: "DELETE" }); conversation = []; renderHistory(); toast("Conversation history deleted."); } catch(e) { toast(e.message); }
  });
  $("#deleteAccountBtn")?.addEventListener("click", async () => {
    if (!window.confirm("This permanently deletes your account, health summaries, sharing permissions, prescriptions, reminders and conversation history. Continue?")) return;
    try { await api("/api/account", { method: "DELETE" }); await clearOfflineDrafts(); conversation = []; setUnauthenticated(); await refreshCsrf(); toast("Your account data has been deleted."); }
    catch (error) { toast(error.message); }
  });
  window.addEventListener("online", async () => { toast("You are back online. Syncing saved drafts…"); try { await refreshCsrf(); const verified = await api("/api/me"); setAuthenticated(verified); } catch {} retryOfflineSummaries(); });

  // Request notification permission only after a user gesture from reminders view.
  $("#refreshRemindersBtn").addEventListener("click", async () => { if ("Notification" in window && Notification.permission === "default") { try { await Notification.requestPermission(); } catch {} } });
  window.addEventListener("beforeinstallprompt", (event) => { event.preventDefault(); installPrompt = event; ui.install.hidden = false; });
  ui.install.addEventListener("click", async () => { if (!installPrompt) return; installPrompt.prompt(); await installPrompt.userChoice; installPrompt = null; ui.install.hidden = true; });

  async function init() {
    try { await refreshCsrf(); } catch {}
    setLanguage("hi-IN", false);
    if ("serviceWorker" in navigator && location.protocol !== "file:") navigator.serviceWorker.register("/sw.js").catch(() => {});
    try { const user = await api("/api/me"); setAuthenticated(user); }
    catch {
      let cachedUser = null;
      try { cachedUser = JSON.parse(sessionStorage.getItem("ss-user") || "null"); } catch {}
      if (!navigator.onLine && cachedUser) { setAuthenticated(cachedUser); toast("Offline mode. Saved records are unavailable until you reconnect."); }
      else setUnauthenticated();
    }
    if ("setAppBadge" in navigator) { /* optional badge support */ }
    window.setInterval(reminderTick, 20000);
  }
  init();
})();
