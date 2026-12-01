"""BM25: a classic way to rank passages by how well they match a query.

A passage scores higher when it contains the query's words, with rarer words
counting more (a passage with "iPhone" matters more than one with "the") and with a
small penalty for very long passages. No model needed; it is fast and predictable,
and good at exact terms and numbers, which matter a lot in financial text.
"""

from __future__ import annotations

import math
import re
from collections import Counter

_TOKEN = re.compile(r"[a-z0-9]+")


def tokenize(text: str) -> list[str]:
    return _TOKEN.findall(text.lower())


class BM25:
    def __init__(self, docs: list[str], k1: float = 1.5, b: float = 0.75) -> None:
        self.k1, self.b = k1, b
        self._tf = [Counter(tokenize(d)) for d in docs]
        self._len = [sum(tf.values()) for tf in self._tf]
        self._avg = (sum(self._len) / len(docs)) if docs else 0.0
        df: Counter[str] = Counter()
        for tf in self._tf:
            df.update(tf.keys())
        n = len(docs)
        self._idf = {t: math.log(1 + (n - c + 0.5) / (c + 0.5)) for t, c in df.items()}

    def scores(self, query: str) -> list[float]:
        terms = [t for t in tokenize(query) if t in self._idf]
        out: list[float] = []
        for tf, length in zip(self._tf, self._len, strict=True):
            score = 0.0
            for t in terms:
                f = tf.get(t, 0)
                if f:
                    norm = f + self.k1 * (1 - self.b + self.b * length / (self._avg or 1))
                    score += self._idf[t] * f * (self.k1 + 1) / norm
            out.append(score)
        return out

    def top(self, query: str, k: int) -> list[tuple[int, float]]:
        scored = sorted(enumerate(self.scores(query)), key=lambda p: (-p[1], p[0]))
        return [(i, s) for i, s in scored[:k] if s > 0]
