"""The single doorway for all model calls.

Every model call in Assay goes through `LLMClient.complete`. That gives one
place that caches, enforces the budget, and records what was asked.

Order of operations for each request:
  1. fingerprint the request
  2. cache hit?  -> return the saved answer (free, no budget used)
  3. offline mode and a miss? -> raise (used in CI so tests never spend money)
  4. check the budget, call the backend, record usage, save to cache
"""

from __future__ import annotations

import threading
from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any, Protocol

from assay.llm.budget import Budget, Pricing
from assay.llm.cache import DiskCache, cache_key


class CacheMissError(RuntimeError):
    """Offline mode: the request was not in the cache, and calling out is forbidden."""


@dataclass(frozen=True)
class LLMRequest:
    model: str
    prompt: str
    system: str = ""
    temperature: float = 0.0  # 0 = (nearly) deterministic, the default for checking tasks
    max_tokens: int = 1024
    # Pin a specific serving provider (used by OpenRouter). Part of the cache key,
    # because the same model name can behave differently on different providers.
    provider: str | None = None
    # JSON Schema the answer must follow, for backends that can enforce it.
    json_schema: dict[str, Any] | None = None
    # OpenRouter: only route to endpoints that support every parameter sent. Off by default,
    # because for some models it filters out every endpoint (404). Strict JSON parsing in
    # the caller catches answers that ignore the schema.
    require_parameters: bool = False

    def payload(self) -> dict[str, object]:
        return {
            "model": self.model,
            "system": self.system,
            "prompt": self.prompt,
            "temperature": self.temperature,
            "max_tokens": self.max_tokens,
            "provider": self.provider,
            "json_schema": self.json_schema,
            "require_parameters": self.require_parameters,
        }


@dataclass(frozen=True)
class BackendResult:
    text: str
    input_tokens: int
    output_tokens: int
    served_by: str = ""  # which provider actually answered, if the backend reports it


@dataclass(frozen=True)
class LLMResponse:
    text: str
    input_tokens: int
    output_tokens: int
    cached: bool
    served_by: str = ""


class LLMBackend(Protocol):
    def complete(self, request: LLMRequest) -> BackendResult: ...


class LLMClient:
    def __init__(
        self,
        backend: LLMBackend,
        cache: DiskCache,
        budget: Budget,
        offline: bool = False,
        pricing_by_model: Mapping[str, Pricing] | None = None,
    ) -> None:
        self.backend = backend
        self.cache = cache
        self.budget = budget
        self.offline = offline
        self.pricing_by_model = dict(pricing_by_model or {})
        self._lock = threading.Lock()  # budget bookkeeping must be safe across threads

    def complete(self, request: LLMRequest) -> LLMResponse:
        key = cache_key(request.payload())
        hit = self.cache.get(key)
        if hit is not None:
            return LLMResponse(
                text=str(hit["text"]),
                input_tokens=int(hit["input_tokens"]),
                output_tokens=int(hit["output_tokens"]),
                cached=True,
                served_by=str(hit.get("served_by", "")),
            )
        if self.offline:
            raise CacheMissError(f"offline mode and no cached answer for request {key[:12]}")
        with self._lock:
            self.budget.check()
        result = self.backend.complete(request)
        with self._lock:
            self.budget.record(
                result.input_tokens,
                result.output_tokens,
                self.pricing_by_model.get(request.model),
            )
        self.cache.put(
            key,
            {
                "text": result.text,
                "input_tokens": result.input_tokens,
                "output_tokens": result.output_tokens,
                "served_by": result.served_by,
                "request": request.payload(),
            },
        )
        return LLMResponse(
            text=result.text,
            input_tokens=result.input_tokens,
            output_tokens=result.output_tokens,
            cached=False,
            served_by=result.served_by,
        )
