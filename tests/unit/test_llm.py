from pathlib import Path

import pytest
from hypothesis import given
from hypothesis import strategies as st

from assay.llm import (
    Budget,
    BudgetExceededError,
    CacheMissError,
    DiskCache,
    FakeBackend,
    LLMClient,
    LLMRequest,
    Pricing,
)
from assay.llm.cache import cache_key


def make_client(
    tmp_path: Path, *, max_calls: int | None = 5, offline: bool = False
) -> tuple[LLMClient, FakeBackend]:
    backend = FakeBackend()
    client = LLMClient(backend, DiskCache(tmp_path), Budget(max_calls=max_calls), offline=offline)
    return client, backend


def test_cache_key_ignores_dict_order() -> None:
    assert cache_key({"a": 1, "b": 2}) == cache_key({"b": 2, "a": 1})


@given(st.dictionaries(st.text(min_size=1, max_size=5), st.integers(), max_size=6))
def test_cache_key_is_deterministic(payload: dict[str, int]) -> None:
    assert cache_key(dict(payload)) == cache_key(dict(reversed(list(payload.items()))))


def test_second_identical_request_is_served_from_cache(tmp_path: Path) -> None:
    client, backend = make_client(tmp_path)
    request = LLMRequest(model="m", prompt="hi")
    first = client.complete(request)
    second = client.complete(request)
    assert not first.cached
    assert second.cached
    assert second.text == first.text
    assert backend.calls == 1


def test_different_parameters_are_different_cache_entries(tmp_path: Path) -> None:
    client, backend = make_client(tmp_path)
    client.complete(LLMRequest(model="m", prompt="hi", temperature=0.0))
    client.complete(LLMRequest(model="m", prompt="hi", temperature=0.7))
    assert backend.calls == 2


def test_cache_hits_do_not_use_budget(tmp_path: Path) -> None:
    client, _ = make_client(tmp_path, max_calls=1)
    request = LLMRequest(model="m", prompt="hi")
    client.complete(request)
    for _ in range(10):
        client.complete(request)  # all hits: would raise if they counted


def test_call_limit_stops_new_calls(tmp_path: Path) -> None:
    client, _ = make_client(tmp_path, max_calls=2)
    client.complete(LLMRequest(model="m", prompt="a"))
    client.complete(LLMRequest(model="m", prompt="b"))
    with pytest.raises(BudgetExceededError):
        client.complete(LLMRequest(model="m", prompt="c"))


def test_cost_limit_stops_new_calls(tmp_path: Path) -> None:
    budget = Budget(max_cost_usd=0.000001, pricing=Pricing(1_000_000.0, 1_000_000.0))
    client = LLMClient(FakeBackend(), DiskCache(tmp_path), budget)
    client.complete(LLMRequest(model="m", prompt="a" * 40))
    with pytest.raises(BudgetExceededError):
        client.complete(LLMRequest(model="m", prompt="b" * 40))


def test_cost_cap_requires_pricing() -> None:
    with pytest.raises(ValueError):
        Budget(max_cost_usd=1.0)


def test_budget_requires_some_limit() -> None:
    with pytest.raises(ValueError):
        Budget()


def test_offline_mode_refuses_a_cache_miss(tmp_path: Path) -> None:
    client, backend = make_client(tmp_path, offline=True)
    with pytest.raises(CacheMissError):
        client.complete(LLMRequest(model="m", prompt="never seen"))
    assert backend.calls == 0


def test_offline_mode_serves_a_prewarmed_cache(tmp_path: Path) -> None:
    warm, _ = make_client(tmp_path)
    request = LLMRequest(model="m", prompt="hi")
    warm.complete(request)
    cold, backend = make_client(tmp_path, offline=True)
    assert cold.complete(request).cached
    assert backend.calls == 0


def test_corrupt_cache_file_is_a_miss_not_an_answer(tmp_path: Path) -> None:
    cache = DiskCache(tmp_path)
    key = cache_key(LLMRequest(model="m", prompt="hi").payload())
    (tmp_path / f"{key}.json").write_text("{not json", encoding="utf-8")
    assert cache.get(key) is None
