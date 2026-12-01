"""Concrete model backends.

FakeBackend: deterministic stand-in for tests. No network, no cost.
AnthropicBackend: direct calls to Anthropic. Key from ANTHROPIC_API_KEY.
OpenRouterBackend: one OpenAI-style API that reaches many model families.
    Key from OPENROUTER_API_KEY.

Keys are read from the environment, and are never stored, logged or cached.
"""

from __future__ import annotations

import json
import os
from collections.abc import Callable
from typing import Any

import httpx

from assay.llm.client import BackendResult, LLMRequest

OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"


class EmptyAnswerError(RuntimeError):
    """The model answered with no text (for example a reasoning model that ran out of tokens)."""


class FakeBackend:
    def __init__(self, responder: Callable[[LLMRequest], str] | None = None) -> None:
        self._responder = responder or (lambda request: f"echo: {request.prompt}")
        self.calls = 0

    def complete(self, request: LLMRequest) -> BackendResult:
        self.calls += 1
        text = self._responder(request)
        # crude token estimate (about 4 characters per token); fine for tests
        return BackendResult(
            text=text,
            input_tokens=max(1, len(request.prompt) // 4),
            output_tokens=max(1, len(text) // 4),
        )


def _with_schema_instruction(request: LLMRequest) -> str:
    """For backends that cannot enforce a schema, ask for it in the prompt instead."""
    if request.json_schema is None:
        return request.prompt
    schema = json.dumps(request.json_schema, sort_keys=True)
    return f"{request.prompt}\n\nRespond with only JSON that matches this JSON Schema:\n{schema}"


class AnthropicBackend:
    def __init__(self) -> None:
        api_key = os.environ.get("ANTHROPIC_API_KEY")
        if not api_key:
            raise RuntimeError("ANTHROPIC_API_KEY is not set")
        try:
            import anthropic
        except ImportError as exc:  # pragma: no cover - depends on optional extra
            raise RuntimeError("install the extra: pip install -e '.[llm]'") from exc
        self._client: Any = anthropic.Anthropic(api_key=api_key)

    def complete(self, request: LLMRequest) -> BackendResult:  # pragma: no cover - live call
        message = self._client.messages.create(
            model=request.model,
            max_tokens=request.max_tokens,
            temperature=request.temperature,
            system=request.system,
            messages=[{"role": "user", "content": _with_schema_instruction(request)}],
        )
        text = "".join(block.text for block in message.content if hasattr(block, "text"))
        return BackendResult(
            text=text,
            input_tokens=message.usage.input_tokens,
            output_tokens=message.usage.output_tokens,
            served_by="anthropic",
        )


class OpenRouterBackend:
    """Calls OpenRouter's OpenAI-compatible chat endpoint.

    Request shape (provider pinning, strict JSON schema) follows OpenRouter's
    documented parameters as I understand them [verify against the current docs].

    Fail-closed rules: an HTTP error, an empty answer or a missing token count
    raises, rather than returning something that looks like a result.
    """

    def __init__(
        self,
        api_key: str | None = None,
        http_client: httpx.Client | None = None,
        url: str = OPENROUTER_URL,
        timeout: float = 60.0,
    ) -> None:
        key = api_key or os.environ.get("OPENROUTER_API_KEY")
        if not key:
            raise RuntimeError("OPENROUTER_API_KEY is not set")
        self._key = key
        self._url = url
        self._http = http_client or httpx.Client(timeout=timeout)

    @staticmethod
    def build_body(request: LLMRequest) -> dict[str, Any]:
        messages: list[dict[str, str]] = []
        if request.system:
            messages.append({"role": "system", "content": request.system})
        messages.append({"role": "user", "content": request.prompt})
        body: dict[str, Any] = {
            "model": request.model,
            "messages": messages,
            "temperature": request.temperature,
            "max_tokens": request.max_tokens,
        }
        if request.json_schema is not None:
            body["response_format"] = {
                "type": "json_schema",
                "json_schema": {"name": "answer", "strict": True, "schema": request.json_schema},
            }
        provider: dict[str, Any] = {}
        if request.provider is not None:
            provider["order"] = [request.provider]
            provider["allow_fallbacks"] = False  # never silently switch to another provider
        if request.require_parameters:
            provider["require_parameters"] = True
        if provider:
            body["provider"] = provider
        return body

    def complete(self, request: LLMRequest) -> BackendResult:
        response = self._http.post(
            self._url,
            headers={"Authorization": f"Bearer {self._key}"},
            json=self.build_body(request),
        )
        response.raise_for_status()
        data = response.json()
        try:
            text = data["choices"][0]["message"]["content"]
            usage = data["usage"]
            input_tokens = int(usage["prompt_tokens"])
            output_tokens = int(usage["completion_tokens"])
        except (KeyError, IndexError, TypeError, ValueError) as exc:
            raise RuntimeError("unexpected OpenRouter response shape") from exc
        if not isinstance(text, str) or not text:
            raise EmptyAnswerError("OpenRouter returned an empty answer")
        return BackendResult(
            text=text,
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            served_by=str(data.get("provider", "")),
        )
