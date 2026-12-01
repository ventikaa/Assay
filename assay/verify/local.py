"""Grounding models that run on this computer: no API, no per-call cost.

HHEMVerifier   Vectara's HHEM-2.1-Open. Given a passage and a claim it returns the
               probability that the claim is consistent with the passage. It answers
               yes or no; it cannot say "contradicted".
NLIVerifier    A three-way natural-language-inference model. For a pair of sentences
               it returns probabilities of entailment (the claim follows),
               contradiction and neutral, so it CAN say "contradicted".

Both are loaded lazily (PyTorch is only imported when one is used), run on the CPU for
repeatable results, and cache every score on disk so thresholds can be changed without
recomputing.

HHEM runs code from its model repository (`trust_remote_code`). That code was read in
full (73 lines, imports only transformers and torch, no network, file or shell access)
and the revision below is the one reviewed. Do not change it without reading the new code.
"""

from __future__ import annotations

import hashlib
import re
import threading
from collections.abc import Sequence
from typing import Any

from assay.core.types import Claim, Evidence, Finding, FindingLabel
from assay.llm.cache import DiskCache
from assay.retrieval.bm25 import BM25
from assay.verify.textual import claim_sentence

HHEM_MODEL = "vectara/hallucination_evaluation_model"
HHEM_REVISION = "de9a5e6ba9ba49531a022dba17e35ffeb2a6fad8"  # reviewed 2026-12-01
NLI_MODEL = "cross-encoder/nli-deberta-v3-base"
NLI_REVISION = "6c749ce3425cd33b46d187e45b92bbf96ee12ec7"  # standard weights, no custom code
_SENT = re.compile(r"(?<=[.!?])\s+(?=[A-Z\"“(])")


def _key(*parts: str) -> str:
    return hashlib.sha256("\x1f".join(parts).encode("utf-8")).hexdigest()


def _empty(claim: Claim, name: str, reason: str) -> Finding:
    return Finding(
        claim_id=claim.id,
        verifier=name,
        label=FindingLabel.NOT_FOUND,
        score=0.0,
        rationale=reason,
    )


class HHEMVerifier:
    name = "hhem"

    def __init__(
        self, threshold: float = 0.5, passages: int = 3, cache_dir: str = ".cache/local"
    ) -> None:
        self.threshold = threshold
        self.passages = passages
        self._cache = DiskCache(cache_dir)
        self._model: Any = None
        # Loading uses PyTorch's meta device, which is not safe from several threads at
        # once, and inference on one CPU gains nothing from parallel calls.
        self._lock = threading.Lock()

    def _load(self) -> Any:
        if self._model is None:
            import torch
            from transformers import AutoModelForSequenceClassification

            torch.set_num_threads(4)
            self._model = AutoModelForSequenceClassification.from_pretrained(
                HHEM_MODEL, revision=HHEM_REVISION, trust_remote_code=True
            )
            self._model.eval()
        return self._model

    def score(self, premise: str, hypothesis: str) -> float:
        key = _key("hhem", HHEM_REVISION, premise, hypothesis)
        hit = self._cache.get(key)
        if hit is not None:
            return float(hit["score"])
        with self._lock:
            value = float(self._load().predict([(premise, hypothesis)])[0])
        self._cache.put(key, {"score": value})
        return value

    def verify(self, claim: Claim, evidence: Sequence[Evidence]) -> Finding:
        if not evidence:
            return _empty(claim, self.name, "no passages retrieved")
        premise = " ".join(e.content for e in evidence[: self.passages])
        probability = self.score(premise, claim_sentence(claim.text))
        supported = probability >= self.threshold
        return Finding(
            claim_id=claim.id,
            verifier=self.name,
            label=FindingLabel.SUPPORTED if supported else FindingLabel.NOT_FOUND,
            score=probability,
            rationale=f"consistency {probability:.2f} vs threshold {self.threshold}",
        )


class NLIVerifier:
    name = "nli"

    def __init__(
        self,
        entail_threshold: float = 0.5,
        contradict_threshold: float = 0.5,
        sentences: int = 8,
        cache_dir: str = ".cache/local",
    ) -> None:
        self.entail_threshold = entail_threshold
        self.contradict_threshold = contradict_threshold
        self.sentences = sentences
        self._cache = DiskCache(cache_dir)
        self._tok: Any = None
        self._model: Any = None
        self._lock = threading.Lock()

    def _load(self) -> tuple[Any, Any]:
        if self._model is None:
            import torch
            from transformers import AutoModelForSequenceClassification, AutoTokenizer

            torch.set_num_threads(4)
            self._tok = AutoTokenizer.from_pretrained(NLI_MODEL, revision=NLI_REVISION)
            self._model = AutoModelForSequenceClassification.from_pretrained(
                NLI_MODEL, revision=NLI_REVISION
            )
            self._model.eval()
        return self._tok, self._model

    def probabilities(self, premise: str, hypothesis: str) -> tuple[float, float]:
        """(P(entailment), P(contradiction)) for one sentence pair."""
        key = _key("nli", NLI_REVISION, premise, hypothesis)
        hit = self._cache.get(key)
        if hit is not None:
            return float(hit["entail"]), float(hit["contradict"])
        import torch

        with self._lock:
            tok, model = self._load()
            inputs = tok(premise, hypothesis, return_tensors="pt", truncation=True, max_length=512)
            with torch.no_grad():
                probs = torch.softmax(model(**inputs).logits, dim=-1)[0]
            labels = {v.lower(): k for k, v in model.config.id2label.items()}
        entail, contradict = (
            float(probs[labels["entailment"]]),
            float(probs[labels["contradiction"]]),
        )
        self._cache.put(key, {"entail": entail, "contradict": contradict})
        return entail, contradict

    def verify(self, claim: Claim, evidence: Sequence[Evidence]) -> Finding:
        if not evidence:
            return _empty(claim, self.name, "no passages retrieved")
        hypotheses = [h.strip() for h in _SENT.split(claim_sentence(claim.text)) if h.strip()]
        pool = [s.strip() for e in evidence for s in _SENT.split(e.content) if s.strip()]
        if not pool or not hypotheses:
            return _empty(claim, self.name, "no sentences to compare")
        searcher = BM25(pool)
        # Every sentence of the claim must be backed. Any sentence that is contradicted and
        # not entailed makes the whole claim contradicted.
        entails: list[float] = []
        contradicts: list[float] = []
        for hypothesis in hypotheses:
            best = searcher.top(hypothesis, self.sentences) or [
                (i, 0.0) for i in range(min(len(pool), self.sentences))
            ]  # no shared words: check the first few sentences rather than only one
            e_max = c_max = 0.0
            for index, _ in best:
                e, c = self.probabilities(pool[index], hypothesis)
                e_max, c_max = max(e_max, e), max(c_max, c)
            entails.append(e_max)
            contradicts.append(c_max)
        entail = min(entails)
        contradict = (
            max(c for e, c in zip(entails, contradicts, strict=True) if e < self.entail_threshold)
            if any(e < self.entail_threshold for e in entails)
            else 0.0
        )
        if entail >= self.entail_threshold:
            label = FindingLabel.SUPPORTED
        elif contradict >= self.contradict_threshold:
            label = FindingLabel.CONTRADICTED
        else:
            label = FindingLabel.NOT_FOUND
        return Finding(
            claim_id=claim.id,
            verifier=self.name,
            label=label,
            score=entail,
            rationale=f"entail {entail:.2f}, contradict {contradict:.2f}",
        )
