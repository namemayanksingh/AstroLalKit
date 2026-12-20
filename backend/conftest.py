import os
# Test-only process flag must be set before importing the backend (production startup guard).
os.environ.setdefault('LKL_TEST_MODE', '1')
import pytest
import app as backend

@pytest.fixture(autouse=True)
def reset_local_test_state(monkeypatch):
    # Suite uses local simulators only; never enable provider/live actions.
    monkeypatch.setattr(backend, 'TEST_MODE', True)
    backend.RATE.clear(); backend.CHALLENGES.clear(); backend.OTP_TRIES.clear(); backend.COOLDOWN.clear()
    backend.FIXTURE_TOKENS.clear(); backend.FIXTURE_TOKEN_ISSUES.clear()
