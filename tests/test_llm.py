# tests/test_llm.py
import pytest
from ai_dev_lib.llm import call_llm_with_retries, RetryConfig

def test_success_first_try(dummy_client_factory):
    client = dummy_client_factory(fail_times=0, response_text="Hello!")
    cfg = RetryConfig(retries=3, sleep_sec=0)
    data, usage = call_llm_with_retries(client, "fake-model", [{"role": "user", "content": "hi"}], cfg)
    assert data["content"] == "Hello!"
    assert usage["prompt_tokens"] == 10
    assert client.calls == 1

def test_success_after_retries(dummy_client_factory):
    client = dummy_client_factory(fail_times=2, response_text="Recovered")
    cfg = RetryConfig(retries=3, sleep_sec=0)
    data, usage = call_llm_with_retries(client, "fake-model", [{"role": "user", "content": "retry"}], cfg)
    assert client.calls == 3         # 2 fejl + 1 succes
    assert data["content"] == "Recovered"

def test_failure_after_max_retries(dummy_client_factory):
    client = dummy_client_factory(fail_times=5)
    cfg = RetryConfig(retries=2, sleep_sec=0)
    with pytest.raises(RuntimeError):
        call_llm_with_retries(client, "fake-model", [{"role": "user", "content": "fail"}], cfg)
    assert client.calls == 2         # stoppede ved max retries

@pytest.mark.parametrize("fails,retries,should_pass", [
    (0, 1, True),
    (1, 1, False),
    (1, 2, True),
    (3, 2, False),
])
def test_matrix_retry_behavior(dummy_client_factory, fails, retries, should_pass):
    client = dummy_client_factory(fail_times=fails, response_text="OK")
    cfg = RetryConfig(retries=retries, sleep_sec=0)
    if should_pass:
        data, _ = call_llm_with_retries(client, "fake-model", [{"role": "user", "content": "x"}], cfg)
        assert data["content"] == "OK"
        assert client.calls == fails + 1
    else:
        with pytest.raises(RuntimeError):
            call_llm_with_retries(client, "fake-model", [{"role": "user", "content": "x"}], cfg)
