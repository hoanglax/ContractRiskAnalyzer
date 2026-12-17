import pytest

from application.adapters import llm


@pytest.fixture(autouse=True)
def block_unmocked_model_transport(monkeypatch):
    def blocked(*args, **kwargs):
        pytest.fail("Model transport must be mocked in backend tests.")

    monkeypatch.setattr(llm._OPENER, "open", blocked)
