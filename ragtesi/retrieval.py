"""Recupero condiviso dalle due configurazioni.

BM25 (lessicale) + embedding densi multilingue, fusi con Reciprocal Rank
Fusion. Il recupero è deterministico e identico per entrambe le
configurazioni, così l'unica variabile sperimentale è il controllo delle evidenze.
"""
from __future__ import annotations

import math
import re
import unicodedata
from collections import Counter
from pathlib import Path

import numpy as np

from .schema import Passage, RetrievedPassage

# Stopword italiane minime: bastano per non far pesare articoli e preposizioni
STOPWORDS = set("""
a ad al allo ai agli all agl alla alle con col coi da dal dallo dai dagli dall dagl dalla dalle di del dello dei degli
dell degl della delle in nel nello nei negli nell negl nella nelle su sul sullo sui sugli sull sugl sulla sulle per tra fra
il lo la i gli le l un uno una un e ed o od ma se che chi cui non piu più come dove quando quale quali quanto quanti
è e' sono essere ha hanno ho si sì no mi ti ci vi ne lo questo questa questi queste quello quella quelli quelle
io tu lui lei noi voi loro mio mia tuo tua suo sua può possono deve devono
""".split())


def normalize(text: str) -> str:
    text = unicodedata.normalize("NFKD", text.lower())
    return "".join(c for c in text if not unicodedata.combining(c))


def tokenize(text: str) -> list[str]:
    tokens = re.findall(r"[a-z0-9]+", normalize(text))
    # stemming molto leggero: tronca le desinenze più frequenti dell'italiano
    out = []
    for t in tokens:
        if t in STOPWORDS or len(t) < 2:
            continue
        if len(t) > 5:
            t = re.sub(r"(azioni|azione|amenti|amento|mente|ibili|abili|ibile|abile|ità|ita|i|e|o|a)$", "", t)
        out.append(t)
    return out


class BM25:
    def __init__(self, docs: list[str], k1: float = 1.5, b: float = 0.75):
        self.k1, self.b = k1, b
        self.tfs = [Counter(tokenize(d)) for d in docs]
        self.lens = np.array([sum(tf.values()) for tf in self.tfs], dtype=float)
        self.avgdl = float(self.lens.mean()) if len(self.lens) else 0.0
        df = Counter(t for tf in self.tfs for t in tf)
        n = len(docs)
        self.idf = {t: math.log(1 + (n - f + 0.5) / (f + 0.5)) for t, f in df.items()}

    def scores(self, query: str) -> np.ndarray:
        q = tokenize(query)
        s = np.zeros(len(self.tfs))
        for i, tf in enumerate(self.tfs):
            denom_base = self.k1 * (1 - self.b + self.b * self.lens[i] / (self.avgdl or 1))
            for t in q:
                f = tf.get(t)
                if f:
                    s[i] += self.idf[t] * f * (self.k1 + 1) / (f + denom_base)
        return s


class DenseIndex:
    """Embedding densi con sentence-transformers (opzionale: pip install .[dense])."""

    def __init__(self, docs: list[str], model_name: str, cache_dir: Path | None = None):
        from sentence_transformers import SentenceTransformer  # import ritardato

        self.model = SentenceTransformer(model_name)
        self.is_e5 = "e5" in model_name.lower()
        cache = cache_dir / f"emb_{re.sub(r'[^a-zA-Z0-9]+', '_', model_name)}.npy" if cache_dir else None
        if cache and cache.exists() and np.load(cache).shape[0] == len(docs):
            self.emb = np.load(cache)
        else:
            prefixed = [("passage: " + d) if self.is_e5 else d for d in docs]
            self.emb = self.model.encode(prefixed, normalize_embeddings=True, show_progress_bar=True)
            if cache:
                np.save(cache, self.emb)

    def scores(self, query: str) -> np.ndarray:
        q = ("query: " + query) if self.is_e5 else query
        qv = self.model.encode([q], normalize_embeddings=True)[0]
        return self.emb @ qv


class Retriever:
    def __init__(self, passages: list[Passage], mode: str = "hybrid", top_k: int = 5,
                 candidates: int = 30, rrf_k: int = 60,
                 embedding_model: str = "intfloat/multilingual-e5-base", index_dir: str | Path | None = None,
                 expand: str = "none"):
        self.passages, self.mode, self.top_k = passages, mode, top_k
        # expand="article": si cerca sui passaggi, ma al modello si passa l'articolo intero
        # (un articolo compare una sola volta). Evita risposte mancate per passaggi troncati.
        self.expand = expand
        self.candidates, self.rrf_k = candidates, rrf_k
        # Il titolo e l'articolo entrano nell'indice: aiutano molto sui regolamenti
        docs = [f"{p.title}. {p.section or ''}\n{p.text}" for p in passages]
        self.bm25 = BM25(docs) if mode in ("bm25", "hybrid") else None
        self.dense = None
        if mode in ("dense", "hybrid"):
            try:
                self.dense = DenseIndex(docs, embedding_model, Path(index_dir) if index_dir else None)
            except ImportError:
                if mode == "dense":
                    raise
                print("[retrieval] sentence-transformers non installato: uso solo BM25.")
                self.mode = "bm25"

    @classmethod
    def from_config(cls, passages: list[Passage], cfg: dict) -> "Retriever":
        r = cfg["retrieval"]
        return cls(passages, mode=r.get("mode", "hybrid"), top_k=r.get("top_k", 5),
                   candidates=r.get("candidates", 30), rrf_k=r.get("rrf_k", 60),
                   embedding_model=r.get("embedding_model", "intfloat/multilingual-e5-base"),
                   index_dir=cfg["corpus"].get("index_dir"), expand=r.get("expand", "none"))

    def _rank(self, scores: np.ndarray) -> list[int]:
        order = np.argsort(-scores, kind="stable")[: self.candidates]
        return [int(i) for i in order if scores[i] > 0 or self.mode == "dense"]

    def retrieve(self, query: str, top_k: int | None = None) -> list[RetrievedPassage]:
        k = top_k or self.top_k
        rankings: list[list[int]] = []
        if self.bm25 is not None:
            rankings.append(self._rank(self.bm25.scores(query)))
        if self.dense is not None:
            rankings.append(self._rank(self.dense.scores(query)))
        fused: dict[int, float] = {}
        for ranking in rankings:
            for r, idx in enumerate(ranking):
                fused[idx] = fused.get(idx, 0.0) + 1.0 / (self.rrf_k + r + 1)
        ranked = sorted(fused.items(), key=lambda x: (-x[1], x[0]))
        if self.expand != "article":
            return [RetrievedPassage(passage=self.passages[i], score=round(sc, 6), rank=r + 1, label=f"P{r + 1}")
                    for r, (i, sc) in enumerate(ranked[:k])]
        out: list[RetrievedPassage] = []
        seen: set[str] = set()
        for i, sc in ranked:
            p = self.passages[i]
            art_id = p.id.rsplit("#", 1)[0]  # es. "regolamentocarrierestudenti#art27"
            if art_id in seen:
                continue
            seen.add(art_id)
            art = p.model_copy(update={"id": art_id, "text": p.article_text or p.text})
            out.append(RetrievedPassage(passage=art, score=round(sc, 6), rank=len(out) + 1, label=f"P{len(out) + 1}"))
            if len(out) == k:
                break
        return out
