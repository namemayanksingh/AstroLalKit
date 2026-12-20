import pytest
import app as backend

@pytest.fixture(autouse=True)
def reset_local_test_state(monkeypatch):
    # The suite deliberately exercises local simulators; never use provider/live mode.
    monkeypatch.setattr(backend, "TEST_MODE", True)
    backend.RATE.clear(); backend.CHALLENGES.clear(); backend.OTP_TRIES.clear(); backend.COOLDOWN.clear()
    backend.FIXTURE_TOKENS.clear(); backend.FIXTURE_TOKEN_ISSUES.clear()
