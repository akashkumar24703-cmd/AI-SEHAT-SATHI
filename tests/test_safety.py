import pytest
from app.services.safety import detect_emergency

@pytest.mark.parametrize("phrase", [
    "I have chest pain",
    "I think I am having a heart attack",
    "I cannot breathe",
    "I have severe difficulty breathing",
    "My face suddenly drooped and my speech is slurred",
    "He is unconscious and not responding",
    "She is having a seizure",
    "My throat is swelling after an allergic reaction",
    "The bleeding will not stop",
    "There was a major accident and a serious head injury",
    "सीने में दर्द हो रहा है",
    "सांस लेने में बहुत दिक्कत है",
    "व्यक्ति बेहोश है",
])
def test_possible_emergency_phrases_trigger(phrase):
    result = detect_emergency(phrase)
    assert result["emergency"] is True
    assert "112" in result["numbers"]
    assert "108" in result["numbers"]


def test_non_emergency_phrase_does_not_trigger_keyword_alert():
    result = detect_emergency("I have had a mild headache since yesterday")
    assert result["emergency"] is False


def test_empty_input_is_safe_and_non_diagnostic():
    result = detect_emergency("")
    assert result["emergency"] is False
    assert "diagnose" in result["message"].lower() or "emergency" in result["message"].lower()
