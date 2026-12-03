"""Thin, resilient LLM client with Anthropic default and pluggable providers."""

from __future__ import annotations

import argparse
import os
import time
from typing import Callable, Dict, Optional

DEFAULT_PROVIDER = "anthropic"
DEFAULT_ANTHROPIC_MODEL = "claude-sonnet-4-20250514"
DEFAULT_TIMEOUT_SECONDS = 60.0
DEFAULT_MAX_RETRIES = 3


class LLMClientError(RuntimeError):
    """Raised when LLM configuration or completion fails."""


def get_default_model(provider: Optional[str] = None) -> str:
    """Return the configured default model name for the active provider."""
    active = (provider or os.environ.get("LLM_PROVIDER") or DEFAULT_PROVIDER).strip().lower()
    if active == "anthropic":
        return os.environ.get("ANTHROPIC_MODEL") or DEFAULT_ANTHROPIC_MODEL
    if active == "openai":
        return os.environ.get("OPENAI_MODEL") or "gpt-4o"
    if active == "gemini":
        return os.environ.get("GEMINI_MODEL") or "gemini-3.5-flash-lite"
    raise LLMClientError(f"Unsupported LLM provider: {active}")


def _complete_anthropic(
    prompt: str,
    system: Optional[str],
    model: str,
    timeout: float,
) -> str:
    """Call Anthropic Messages API and return concatenated text content."""
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        raise LLMClientError(
            "ANTHROPIC_API_KEY environment variable is not set. "
            "Export ANTHROPIC_API_KEY before calling llm_client.complete()."
        )
    try:
        import anthropic
    except ImportError as exc:
        raise LLMClientError("The 'anthropic' package is not installed.") from exc

    client = anthropic.Anthropic(api_key=api_key, timeout=timeout, max_retries=0)
    kwargs = {
        "model": model,
        "max_tokens": 4096,
        "messages": [{"role": "user", "content": prompt}],
    }
    if system:
        kwargs["system"] = system

    response = client.messages.create(**kwargs)
    text_parts = [
        block.text for block in response.content if getattr(block, "type", None) == "text"
    ]
    if not text_parts:
        raise LLMClientError("Anthropic returned a response with no text blocks.")
    return "\n".join(text_parts)


def _complete_openai(
    prompt: str,
    system: Optional[str],
    model: str,
    timeout: float,
) -> str:
    """Extension hook for OpenAI Chat Completions API."""
    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key:
        raise LLMClientError("OPENAI_API_KEY environment variable is not set.")
    try:
        import openai
    except ImportError as exc:
        raise LLMClientError("Install the 'openai' package to use the openai provider.") from exc

    client = openai.OpenAI(api_key=api_key, timeout=timeout)
    messages = []
    if system:
        messages.append({"role": "system", "content": system})
    messages.append({"role": "user", "content": prompt})
    resp = client.chat.completions.create(model=model, messages=messages)
    return resp.choices[0].message.content or ""


def _complete_gemini(
    prompt: str,
    system: Optional[str],
    model: str,
    timeout: float,
) -> str:
    """Extension hook for Google Gemini API."""
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        raise LLMClientError("GEMINI_API_KEY environment variable is not set.")
    try:
        from google import genai
    except ImportError as exc:
        raise LLMClientError("Install 'google-genai' to use the gemini provider.") from exc

    client = genai.Client(api_key=api_key)
    config = {"system_instruction": system} if system else None
    resp = client.models.generate_content(model=model, contents=prompt, config=config)
    return resp.text or ""


_PROVIDERS: Dict[str, Callable[[str, Optional[str], str, float], str]] = {
    "anthropic": _complete_anthropic,
    "openai": _complete_openai,
    "gemini": _complete_gemini,
}


def _is_retryable_error(exc: Exception) -> bool:
    """Return True if an exception represents a transient network, rate-limit, or 5xx error."""
    if isinstance(exc, LLMClientError):
        return False
    status_code = getattr(exc, "status_code", None) or getattr(exc, "code", None)
    if isinstance(status_code, int):
        return status_code == 429 or status_code >= 500
    name = type(exc).__name__.lower()
    return any(tok in name for tok in ("timeout", "connection", "ratelimit", "internalserver"))


def complete(
    prompt: str,
    system: Optional[str] = None,
    model: Optional[str] = None,
    *,
    provider: Optional[str] = None,
    timeout: float = DEFAULT_TIMEOUT_SECONDS,
    max_retries: int = DEFAULT_MAX_RETRIES,
) -> str:
    """Complete a prompt using the configured LLM provider with exponential backoff retries."""
    active_provider = (
        provider or os.environ.get("LLM_PROVIDER") or DEFAULT_PROVIDER
    ).strip().lower()
    if active_provider not in _PROVIDERS:
        raise LLMClientError(
            f"Unknown LLM provider '{active_provider}'. Available: {sorted(_PROVIDERS)}"
        )

    chosen_model = model or get_default_model(active_provider)
    caller = _PROVIDERS[active_provider]

    last_exc: Optional[Exception] = None
    for attempt in range(max_retries + 1):
        try:
            return caller(prompt, system, chosen_model, timeout)
        except Exception as exc:
            last_exc = exc
            if attempt >= max_retries or not _is_retryable_error(exc):
                if isinstance(exc, LLMClientError):
                    raise
                raise LLMClientError(
                    f"LLM completion failed ({active_provider}/{chosen_model}): {exc}"
                ) from exc
            delay = min(16.0, 1.0 * (2 ** attempt))
            time.sleep(delay)

    raise LLMClientError(f"LLM completion exhausted retries: {last_exc}")


def main() -> int:
    """CLI smoke test for llm_client."""
    parser = argparse.ArgumentParser(description="Test llm_client.complete() from the CLI.")
    parser.add_argument("--prompt", default="Reply with the single word: OK", help="Prompt text")
    parser.add_argument("--system", default=None, help="Optional system prompt")
    parser.add_argument("--model", default=None, help="Optional model override")
    parser.add_argument(
        "--check-config",
        action="store_true",
        help="Only check active provider/model and API key presence without making a call",
    )
    args = parser.parse_args()

    provider = (os.environ.get("LLM_PROVIDER") or DEFAULT_PROVIDER).strip().lower()
    model = args.model or get_default_model(provider)
    env_var = {
        "anthropic": "ANTHROPIC_API_KEY",
        "openai": "OPENAI_API_KEY",
        "gemini": "GEMINI_API_KEY",
    }.get(provider, "ANTHROPIC_API_KEY")

    if args.check_config:
        has_key = bool(os.environ.get(env_var))
        print(f"provider={provider} model={model} {env_var}_set={has_key}")
        return 0 if has_key else 1

    print(complete(args.prompt, system=args.system, model=model))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
