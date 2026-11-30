import re
from dataclasses import dataclass, asdict

# These are safety prompts, not diagnostic rules. A match means: seek urgent help.
RULES = {
    "chest_pain": [r"chest pain", r"pain in (my )?chest", r"सीने में दर्द", r"छाती में दर्द", r"seene me dard", r"chhati mein dard"],
    "heart_attack_warning": [r"heart attack", r"heart-attack", r"दिल का दौरा", r"dil ka daura"],
    "severe_breathing": [r"severe(ly)? (difficulty|trouble) breathing", r"difficulty breathing", r"trouble breathing", r"shortness of breath", r"cannot breathe", r"can't breathe", r"can't catch my breath", r"gasping", r"choking", r"सांस नहीं आ रही", r"सांस लेने में बहुत दिक्कत", r"सांस फूल रही", r"saans nahi aa rahi", r"saans lene me dikkat", r"saans phool rahi"],
    "stroke_signs": [r"face droop(?:ed)?", r"one side (weak|numb)", r"slurred speech", r"speech is slurred", r"sudden weakness", r"चेहरा टेढ़ा", r"बोलने में अचानक दिक्कत", r"एक तरफ कमजोरी", r"muh tedha", r"bolne me achanak dikkat"],
    "unconsciousness": [r"unconscious", r"not responding", r"not waking up", r"बेहोश", r"होश नहीं", r"behosh", r"hosh nahi"],
    "seizure": [r"seizure", r"convulsion", r"fits", r"दौरा पड़", r"दौरे पड़", r"mirgi ka daura", r"daura pad"],
    "severe_allergy": [r"throat (is )?swelling", r"tongue swelling", r"lip swelling", r"face swelling and breathing", r"severe allergic", r"allergic reaction with swelling", r"anaphylaxis", r"गला सूज", r"जीभ सूज", r"होंठ सूज", r"allergy se saans"],
    "heavy_bleeding": [r"uncontrolled bleeding", r"bleeding (?:will not|won't) stop", r"bleeding is not stopping", r"बहुत खून बह", r"खून बंद नहीं", r"bahut khoon beh", r"khoon band nahi"],
    "major_injury": [r"major accident", r"serious accident", r"severe injury", r"serious head injury", r"severe burn", r"major burn", r"drowning", r"poisoning", r"overdose", r"गंभीर चोट", r"बड़ा हादसा", r"जलने से गंभीर चोट"],
}

@dataclass
class TriageResult:
    emergency: bool
    categories: list[str]
    title: str
    message: str
    numbers: list[str]


def detect_emergency(text: str) -> dict:
    source = (text or "").lower()
    matched = []
    for category, patterns in RULES.items():
        if any(re.search(pattern, source, flags=re.IGNORECASE) for pattern in patterns):
            matched.append(category)
    if matched:
        result = TriageResult(
            emergency=True,
            categories=matched,
            title="Possible emergency — get medical help now",
            message=(
                "Your words include a possible emergency warning sign. This app cannot assess or diagnose it. "
                "Call 112 or 108 in India now, or ask someone nearby to contact emergency services and take you "
                "to the nearest emergency department. Do not delay for this app."
            ),
            numbers=["112", "108"],
        )
    else:
        result = TriageResult(
            emergency=False,
            categories=[],
            title="No emergency phrase detected",
            message="This automated check cannot rule out an emergency. If you feel unsafe or symptoms are severe or getting worse, seek urgent medical help.",
            numbers=["112", "108"],
        )
    return asdict(result)
