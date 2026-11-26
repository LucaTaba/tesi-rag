"""Interfaccia verso il modello linguistico.

- AnthropicLLM: Claude tramite l'SDK ufficiale `anthropic`.
- MockLLM: modello finto e deterministico per test e sviluppo senza costi.

Nota per la tesi: sui modelli Claude attuali (es. Opus 5.5) i parametri di
campionamento (temperature/top_p) non sono più accettati, quindi le risposte
non sono perfettamente deterministiche. Per misurare la variabilità conviene
ripetere le esecuzioni (opzione --repeats) e riportarla.
"""
from __future__ import annotations

import json
import re
import time
from dataclasses import dataclass, field
from typing import Optional, Type

from pydantic import BaseModel


@dataclass
class LLMResult:
    text: str
    parsed: Optional[BaseModel] = None
    usage: dict = field(default_factory=dict)
    latency_s: float = 0.0


class LLM:
    name = "base"

    def generate(self, system: str, user: str) -> LLMResult:
        raise NotImplementedError

    def generate_structured(self, system: str, user: str, schema: Type[BaseModel]) -> LLMResult:
        raise NotImplementedError


class AnthropicLLM(LLM):
    def __init__(self, model: str = "claude-opus-5-5", max_tokens: int = 4000, effort: str = "medium"):
        import anthropic  # import ritardato: serve solo se si usa Claude

        self.client = anthropic.Anthropic()  # legge ANTHROPIC_API_KEY dall'ambiente
        self.model, self.max_tokens, self.effort = model, max_tokens, effort
        self.name = f"anthropic:{model}"

    def _usage(self, resp) -> dict:
        u = resp.usage
        return {"input_tokens": u.input_tokens, "output_tokens": u.output_tokens}

    @staticmethod
    def _check(resp):
        if resp.stop_reason == "refusal":
            raise RuntimeError(f"Il modello ha rifiutato la richiesta: {resp.stop_details}")

    def generate(self, system: str, user: str) -> LLMResult:
        t0 = time.time()
        resp = self.client.messages.create(
            model=self.model, max_tokens=self.max_tokens, system=system,
            output_config={"effort": self.effort},
            messages=[{"role": "user", "content": user}],
        )
        self._check(resp)
        text = "".join(b.text for b in resp.content if b.type == "text")
        return LLMResult(text=text.strip(), usage=self._usage(resp), latency_s=time.time() - t0)

    def generate_structured(self, system: str, user: str, schema: Type[BaseModel]) -> LLMResult:
        t0 = time.time()
        resp = self.client.messages.parse(
            model=self.model, max_tokens=self.max_tokens, system=system,
            output_config={"effort": self.effort},
            messages=[{"role": "user", "content": user}],
            output_format=schema,
        )
        self._check(resp)
        parsed = resp.parsed_output
        return LLMResult(text=parsed.model_dump_json(), parsed=parsed,
                         usage=self._usage(resp), latency_s=time.time() - t0)


class MockLLM(LLM):
    """Modello finto: serve solo a verificare che la pipeline funzioni.

    - Generazione: riassume il primo passaggio citandolo.
    - Controllo evidenze: 'sufficient' se il passaggio migliore copre abbastanza
      parole della domanda, altrimenti 'insufficient'.
    """
    name = "mock"

    def generate(self, system: str, user: str) -> LLMResult:
        m = re.search(r"\[(P\d+)\][^\n]*\n(.+?)(?:\n\n|\Z)", user, re.S)
        if not m:
            return LLMResult(text="Non ho trovato informazioni sufficienti nei documenti forniti.")
        sentence = re.split(r"(?<=[.;])\s", m.group(2).strip())[0]
        return LLMResult(text=f"{sentence} [{m.group(1)}]")

    def generate_structured(self, system: str, user: str, schema: Type[BaseModel]) -> LLMResult:
        from .retrieval import tokenize

        q = re.search(r"DOMANDA:\s*(.+)", user)
        question = set(tokenize(q.group(1))) if q else set()
        best, best_label = 0.0, None
        for label, body in re.findall(r"\[(P\d+)\][^\n]*\n(.+?)(?=\n\[P\d+\]|\nDOMANDA:|\Z)", user, re.S):
            cov = len(question & set(tokenize(body))) / (len(question) or 1)
            if cov > best:
                best, best_label = cov, label
        verdict = "sufficient" if best >= 0.6 else "insufficient"
        data = {"verdict": verdict, "rationale": f"copertura lessicale {best:.2f}",
                "supporting": [best_label] if best_label and verdict == "sufficient" else [],
                "missing": "" if verdict == "sufficient" else "informazione non presente",
                "clarification_question": ""}
        parsed = schema(**data)
        return LLMResult(text=json.dumps(data, ensure_ascii=False), parsed=parsed)


def make_llm(cfg: dict) -> LLM:
    c = cfg["llm"]
    provider = c.get("provider", "mock")
    if provider == "mock":
        return MockLLM()
    if provider == "anthropic":
        return AnthropicLLM(model=c.get("model") or "claude-opus-5-5",
                            max_tokens=c.get("max_tokens", 4000), effort=c.get("effort", "medium"))
    raise ValueError(f"Provider LLM sconosciuto: {provider}")
