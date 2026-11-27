import pytest


@pytest.fixture(autouse=True)
def clean_env(monkeypatch):
    """Exercise switches left on in your shell shouldn't change test results."""
    for var in ("BROKEN_TOOLS", "INJECT_NEWS"):
        monkeypatch.delenv(var, raising=False)
