import json
from typing import Any

import httpx
import pytest

from assay.llm import EmptyAnswerError, LLMRequest, OpenRouterBackend
from assay.llm.cache import cache_key


def backend_with(handler: Any) -> OpenRouterBackend:
    client = httpx.Client(transport=httpx.MockTransport(handler))
    return OpenRouterBackend(api_key="test-key", http_client=client)


def ok_response(**overrides: Any) -> dict[str, Any]:
    data: dict[str, Any] = {
        "choices": [{"message": {"content": '{"label": "supported"}'}}],
        "usage": {"prompt_tokens": 12, "completion_tokens": 5},
        "provider": "SomeProvider",
    }
    data.update(overrides)
    return data


def test_missing_key_is_an_error(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("OPENROUTER_API_KEY", raising=False)
    with pytest.raises(RuntimeError):
        OpenRouterBackend()


def test_body_has_no_provider_block_by_default() -> None:
    body = OpenRouterBackend.build_body(LLMRequest(model="m", prompt="hi"))
    assert "provider" not in body
    assert "response_format" not in body
    assert body["messages"] == [{"role": "user", "content": "hi"}]


def test_system_prompt_is_sent_first() -> None:
    body = OpenRouterBackend.build_body(LLMRequest(model="m", prompt="hi", system="rules"))
    assert body["messages"][0] == {"role": "system", "content": "rules"}


def test_pinned_provider_disables_fallbacks() -> None:
    body = OpenRouterBackend.build_body(LLMRequest(model="m", prompt="hi", provider="P"))
    assert body["provider"] == {"order": ["P"], "allow_fallbacks": False}


def test_schema_request_is_strict() -> None:
    schema = {"type": "object"}
    body = OpenRouterBackend.build_body(LLMRequest(model="m", prompt="hi", json_schema=schema))
    assert body["response_format"]["json_schema"]["strict"] is True
    assert body["response_format"]["json_schema"]["schema"] == schema
    assert "provider" not in body  # require_parameters is opt-in (it can cause 404s)


def test_require_parameters_is_opt_in() -> None:
    request = LLMRequest(
        model="m", prompt="hi", json_schema={"type": "object"}, require_parameters=True
    )
    assert OpenRouterBackend.build_body(request)["provider"]["require_parameters"] is True


def test_successful_call_is_parsed() -> None:
    seen: dict[str, Any] = {}

    def handler(request: httpx.Request) -> httpx.Response:
        seen["auth"] = request.headers["authorization"]
        seen["body"] = json.loads(request.content)
        return httpx.Response(200, json=ok_response())

    result = backend_with(handler).complete(LLMRequest(model="m", prompt="hi"))
    assert result.text == '{"label": "supported"}'
    assert (result.input_tokens, result.output_tokens) == (12, 5)
    assert result.served_by == "SomeProvider"
    assert seen["auth"] == "Bearer test-key"
    assert seen["body"]["model"] == "m"


def test_http_error_raises() -> None:
    backend = backend_with(lambda request: httpx.Response(429, json={"error": "rate limited"}))
    with pytest.raises(httpx.HTTPStatusError):
        backend.complete(LLMRequest(model="m", prompt="hi"))


def test_empty_answer_fails_closed() -> None:
    data = ok_response(choices=[{"message": {"content": ""}}])
    backend = backend_with(lambda request: httpx.Response(200, json=data))
    with pytest.raises(EmptyAnswerError):
        backend.complete(LLMRequest(model="m", prompt="hi"))


def test_missing_usage_fails_closed() -> None:
    data = ok_response()
    del data["usage"]
    backend = backend_with(lambda request: httpx.Response(200, json=data))
    with pytest.raises(RuntimeError):
        backend.complete(LLMRequest(model="m", prompt="hi"))


def test_provider_and_schema_change_the_cache_key() -> None:
    base = LLMRequest(model="m", prompt="hi")
    pinned = LLMRequest(model="m", prompt="hi", provider="P")
    schema = LLMRequest(model="m", prompt="hi", json_schema={"type": "object"})
    keys = {cache_key(r.payload()) for r in (base, pinned, schema)}
    assert len(keys) == 3
