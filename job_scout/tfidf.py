"""Tiny TF-IDF vectorizer + cosine similarity (pure stdlib)."""
from __future__ import annotations
import math
import re
from collections import Counter

_STOP = {"the", "a", "an", "and", "or", "for", "with", "to", "of", "in",
         "on", "at", "is", "are", "we", "you", "will", "our", "job"}


def tokens(text: str):
    return [t for t in re.findall(r"[a-z0-9+#]+", str(text).lower())
            if t not in _STOP and len(t) > 1]


class TfidfIndex:
    def __init__(self, docs):
        self.docs = [tokens(d) for d in docs]
        n = len(self.docs) or 1
        df = Counter()
        for doc in self.docs:
            df.update(set(doc))
        self.idf = {t: math.log((1 + n) / (1 + c)) + 1.0 for t, c in df.items()}
        self.vectors = [self._vec(doc) for doc in self.docs]

    def _vec(self, toks):
        if not toks:
            return {}
        counts = Counter(toks)
        vec = {t: (c / len(toks)) * self.idf.get(t, 1.0) for t, c in counts.items()}
        norm = math.sqrt(sum(v * v for v in vec.values())) or 1.0
        return {t: v / norm for t, v in vec.items()}

    def similarity(self, query: str, doc_index: int) -> float:
        q = self._vec(tokens(query))
        d = self.vectors[doc_index]
        if not q or not d:
            return 0.0
        small, big = (q, d) if len(q) < len(d) else (d, q)
        return max(0.0, min(1.0, sum(v * big.get(t, 0.0) for t, v in small.items())))
