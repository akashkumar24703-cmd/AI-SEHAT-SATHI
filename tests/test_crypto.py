from app.crypto import encrypt_text, decrypt_text, encrypt_json, decrypt_json, encrypt_bytes, decrypt_bytes


def test_text_encryption_round_trip_and_ciphertext_differs():
    plaintext = "Patient reports headache and body pain"
    encrypted = encrypt_text(plaintext)
    assert encrypted != plaintext
    assert decrypt_text(encrypted) == plaintext


def test_json_encryption_round_trip():
    data = {"symptoms": "headache", "duration": "2 days", "severity": "Not reported"}
    assert decrypt_json(encrypt_json(data)) == data


def test_binary_encryption_round_trip():
    data = b"\x89PNG\r\nexample-private-prescription"
    assert decrypt_bytes(encrypt_bytes(data)) == data
