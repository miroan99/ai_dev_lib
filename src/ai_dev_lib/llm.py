from typing import Any, Dict, Tuple
import time

class RetryConfig:
    def __init__(self, retries: int = 3, sleep_sec: float = 2.0):
        self.retries = retries
        self.sleep_sec = sleep_sec

def call_llm_with_retries(client, model: str, messages: list[dict[str, str]],
                          cfg: RetryConfig) -> Tuple[Dict[str, Any], Dict[str, Any]]:
    """Kapsler LLM-kald + retries og returnerer (data, usage)."""
    last_err = None
    for attempt in range(1, cfg.retries + 1):
        try:
            resp = client.chat.completions.create(model=model, messages=messages)
            data = resp.choices[0].message
            usage = getattr(resp, "usage", {}) or {}
            return data, usage
        except Exception as e:
            last_err = e
            if attempt < cfg.retries:
                time.sleep(cfg.sleep_sec)
    raise last_err
