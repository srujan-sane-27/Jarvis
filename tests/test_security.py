import time
import bcrypt
from fastapi.testclient import TestClient
from src.security.auth import SecurityManager
from src.main import app


def test_phrase_normalization():
    sec = SecurityManager()
    assert sec._normalize_phrase("Omega-Protocol-9") == "omega protocol 9"
    assert sec._normalize_phrase("omega protocol nine") == "omega protocol 9"
    assert sec._normalize_phrase("Authorization Code: Omega Protocol 9!") == "authorization code omega protocol 9"


def test_passcode_verification():
    sec = SecurityManager()
    sec.settings.JARVIS_PASSCODE_HASH = bcrypt.hashpw(
        b"omega protocol 9", bcrypt.gensalt()
    ).decode()

    # Incorrect attempt
    success, msg = sec.verify_passcode("open sesame")
    assert not success
    assert "Authorization failed" in msg
    assert "open sesame" not in msg

    # Exact phrase and spoken-number variant pass
    success, _ = sec.verify_passcode("omega protocol 9")
    assert success
    assert sec.is_session_active()

    sec.lock_system()
    assert not sec.is_session_active()

    success, _ = sec.verify_passcode("omega protocol nine")
    assert success
    sec.lock_system()


def test_lockout_after_three_failures(monkeypatch):
    now = 1000.0
    monkeypatch.setattr(time, "time", lambda: now)

    sec = SecurityManager()
    sec.settings.JARVIS_PASSCODE_HASH = bcrypt.hashpw(
        b"omega protocol 9", bcrypt.gensalt()
    ).decode()

    for _ in range(3):
        ok, _ = sec.verify_passcode("wrong")
        assert not ok

    # 4th attempt (even with correct code) is rejected during lockout
    ok, msg = sec.verify_passcode("omega protocol 9")
    assert not ok
    assert "lockout" in msg.lower()

    # Advance past 60s lockout
    now += 61.0
    ok, _ = sec.verify_passcode("omega protocol 9")
    assert ok


def test_api_auth_protection():
    client = TestClient(app)
    assert client.get("/api/status").status_code == 200

    assert client.post("/api/security/set-passcode", json={"new_code": "alpha 7"}).status_code == 401
    assert client.post("/api/security/reset-lockout").status_code == 401
    assert client.post("/api/config/set-email-password", json={"password": "abcd efgh ijkl mnop"}).status_code == 401
