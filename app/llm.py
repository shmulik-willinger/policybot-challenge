"""One function that calls the model.

LLM_PROVIDER=openai_compat posts to {LLM_BASE_URL}/chat/completions.
LLM_PROVIDER=mock returns canned text and estimated token counts, at no cost.
"""

import httpx

from . import config


class LLMError(Exception):
    pass


def complete(messages: list[dict]) -> tuple[str, dict]:
    """Return (text, usage). usage has model, input_tokens and output_tokens."""
    if config.LLM_PROVIDER == "mock":
        return _mock(messages)
    if config.LLM_PROVIDER != "openai_compat":
        raise LLMError(f"Unknown LLM_PROVIDER: {config.LLM_PROVIDER}")
    if not config.LLM_BASE_URL or not config.LLM_MODEL:
        raise LLMError("Set LLM_BASE_URL and LLM_MODEL (see .env.example)")

    response = httpx.post(
        f"{config.LLM_BASE_URL}/chat/completions",
        headers={"Authorization": f"Bearer {config.LLM_API_KEY}"},
        json={
            "model": config.LLM_MODEL,
            "messages": messages,
            "max_tokens": config.MAX_TOKENS,
            "temperature": config.TEMPERATURE,
        },
        timeout=None,
    )
    body = response.json()
    text = body["choices"][0]["message"]["content"]
    usage = body.get("usage", {})
    return text, {
        "model": config.LLM_MODEL,
        "input_tokens": usage.get("prompt_tokens", 0),
        "output_tokens": usage.get("completion_tokens", 0),
    }


def _mock(messages: list[dict]) -> tuple[str, dict]:
    prompt_chars = sum(len(m["content"]) for m in messages)
    question = messages[-1]["content"].strip().splitlines()[-1][:120]
    text = f"[mock model] I received: {question}"
    return text, {
        "model": "mock",
        "input_tokens": prompt_chars // 4,
        "output_tokens": len(text) // 4,
    }
