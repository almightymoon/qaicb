# tests/conftest.py
import os
import pytest

@pytest.fixture(autouse=True)
def set_test_env_vars(monkeypatch):
    # Ensure generation backends are stubbed
    monkeypatch.setenv("LOCAL_GEN_BACKEND", "stub")
    monkeypatch.setenv("HF_MODEL_ID", "")
    monkeypatch.setenv("TS_URL", "")
    # Ensure no redis is used by default in tests (in CI we spin a redis service)
    monkeypatch.setenv("REDIS_URL", os.getenv("REDIS_URL", ""))
    # Torchreq backend for tests
    monkeypatch.setenv("TORCHREQ_BACKEND_INGEST_URL", os.getenv("TORCHREQ_BACKEND_INGEST_URL", "http://localhost:8000/ingest"))
