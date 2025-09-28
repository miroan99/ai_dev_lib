# tests/conftest.py
import pytest

class _DummyResponse:
    def __init__(self, content: str, usage=None):
        self.choices = [type("Choice", (), {"message": {"role": "assistant", "content": content}})()]
        self.usage = usage or {"prompt_tokens": 10, "completion_tokens": 20}

class _DummyClient:
    """
    Minimal fake klient der emulerer:
      client.chat.completions.create(model=..., messages=...)
    og fejler de første 'fail_times' kald.
    """
    def __init__(self, fail_times: int = 0, response_text: str = "Hello!"):
        self.calls = 0
        self.fail_times = fail_times
        self.response_text = response_text
        # Emuler OpenAI-klientens form: client.chat.completions.create(...)
        self.chat = self
        self.completions = self

    def create(self, model, messages):
        self.calls += 1
        if self.calls <= self.fail_times:
            raise RuntimeError("Temporary failure")
        return _DummyResponse(self.response_text)

@pytest.fixture
def dummy_client_factory():
    """
    Returnerer en factory-funktion, så tests kan lave en _DummyClient
    med forskellig 'fail_times' pr. test.
    """
    def _make(fail_times: int = 0, response_text: str = "Hello!"):
        return _DummyClient(fail_times=fail_times, response_text=response_text)
    return _make
