"""Le due configurazioni sperimentali.

A) BaselineRAG: recupero -> generazione con citazioni.
B) EvidenceCheckRAG: recupero -> controllo esplicito della sufficienza ->
   generazione (se sufficiente) oppure astensione / richiesta di chiarimento.
"""
from __future__ import annotations

import re
import time

from .llm import LLM
from .prompts import (ABSTAIN_MARKER, GENERATION_SYSTEM, SUFFICIENCY_SYSTEM,
                      SufficiencyOutput, user_prompt)
from .retrieval import Retriever
from .schema import Decision, RAGResponse, SufficiencyJudgment

# Riconosce "[P1]" ma anche "[P1, Art. 27 c. 13]" e "[P1, P2]".
_BRACKET_RE = re.compile(r"\[(P\d+[^\]]*)\]")
_LABEL_RE = re.compile(r"(?<![\w-])P\d+\b")


def cited_labels(text: str) -> list[str]:
    """Etichette dei passaggi citati, senza ripetizioni e nell'ordine in cui compaiono."""
    return list(dict.fromkeys(l for b in _BRACKET_RE.findall(text) for l in _LABEL_RE.findall(b)))


ABSTAIN_TEXT = ("Non ho trovato nei regolamenti disponibili informazioni sufficienti per rispondere "
                "con certezza a questa domanda.")


def _merge_usage(*usages: dict) -> dict:
    out: dict[str, int] = {}
    for u in usages:
        for k, v in (u or {}).items():
            out[k] = out.get(k, 0) + v
    return out


class BaselineRAG:
    name = "baseline"

    def __init__(self, retriever: Retriever, llm: LLM):
        self.retriever, self.llm = retriever, llm

    def _generate(self, question, retrieved):
        res = self.llm.generate(GENERATION_SYSTEM, user_prompt(question, retrieved))
        text = res.text
        # Anche il baseline può astenersi spontaneamente (istruzione "non inventare"):
        # lo registriamo, perché è il termine di confronto per la configurazione B.
        decision = Decision.abstain if text.lstrip().startswith(ABSTAIN_MARKER) else Decision.answer
        if decision == Decision.abstain:
            text = text.replace(ABSTAIN_MARKER, "").strip() or ABSTAIN_TEXT
        labels = cited_labels(text)
        by_label = {r.label: r.passage.id for r in retrieved}
        return decision, text, labels, [by_label[l] for l in labels if l in by_label], res

    def answer(self, question: str, question_id: str | None = None) -> RAGResponse:
        t0 = time.perf_counter()
        retrieved = self.retriever.retrieve(question)
        timings = {"recupero": round(time.perf_counter() - t0, 3)}
        decision, text, labels, ids, res = self._generate(question, retrieved)
        timings["generazione"] = round(res.latency_s, 3)
        return RAGResponse(question_id=question_id, question=question, config=self.name,
                           decision=decision, answer=text, citations=labels, cited_passage_ids=ids,
                           retrieved=retrieved, raw_outputs={"generation": res.text},
                           latency_s=round(time.perf_counter() - t0, 3), timings=timings, usage=res.usage)


class EvidenceCheckRAG(BaselineRAG):
    name = "evidence_check"

    def answer(self, question: str, question_id: str | None = None) -> RAGResponse:
        t0 = time.perf_counter()
        retrieved = self.retriever.retrieve(question)
        timings = {"recupero": round(time.perf_counter() - t0, 3)}
        check = self.llm.generate_structured(SUFFICIENCY_SYSTEM, user_prompt(question, retrieved),
                                             SufficiencyOutput)
        timings["controllo"] = round(check.latency_s, 3)
        j = SufficiencyJudgment(**check.parsed.model_dump())
        raw = {"sufficiency": check.text}

        if j.verdict == "sufficient":
            decision, text, labels, ids, gen = self._generate(question, retrieved)
            raw["generation"] = gen.text
            timings["generazione"] = round(gen.latency_s, 3)
            usage = _merge_usage(check.usage, gen.usage)
        else:
            labels, ids, usage = [], [], check.usage
            if j.verdict == "ambiguous" and j.clarification_question:
                decision, text = Decision.clarify, j.clarification_question
            else:
                decision = Decision.abstain
                text = ABSTAIN_TEXT + (f" Informazione mancante: {j.missing}" if j.missing else "")

        return RAGResponse(question_id=question_id, question=question, config=self.name,
                           decision=decision, answer=text, citations=labels, cited_passage_ids=ids,
                           retrieved=retrieved, sufficiency=j, raw_outputs=raw,
                           latency_s=round(time.perf_counter() - t0, 3), timings=timings, usage=usage)


CONFIGS = {"baseline": BaselineRAG, "evidence_check": EvidenceCheckRAG}


def make_pipeline(name: str, retriever: Retriever, llm: LLM):
    return CONFIGS[name](retriever, llm)
