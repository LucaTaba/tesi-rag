"""Strutture dati condivise da tutto il prototipo."""
from __future__ import annotations

from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field


class Passage(BaseModel):
    """Un passaggio del corpus, l'unità che viene recuperata e citata."""
    id: str                       # es. "reg_esami#art5#1"
    doc_id: str                   # nome del file sorgente senza estensione
    title: str                    # titolo del documento
    section: Optional[str] = None # es. "Art. 5 - Appelli d'esame"
    page: Optional[int] = None
    text: str
    article_text: Optional[str] = None  # testo dell'intero articolo da cui viene il passaggio


class RetrievedPassage(BaseModel):
    passage: Passage
    score: float
    rank: int
    label: str = ""               # etichetta usata nel prompt, es. "P1"


class QuestionType(str, Enum):
    answerable = "answerable"       # il corpus contiene la risposta
    unanswerable = "unanswerable"   # il corpus non contiene informazioni sufficienti
    ambiguous = "ambiguous"         # serve un chiarimento (es. corso di laurea non specificato)


class Decision(str, Enum):
    answer = "answer"
    abstain = "abstain"
    clarify = "clarify"


# Comportamento atteso per ciascun tipo di domanda
EXPECTED_DECISION = {
    QuestionType.answerable: Decision.answer,
    QuestionType.unanswerable: Decision.abstain,
    QuestionType.ambiguous: Decision.clarify,
}


class DatasetItem(BaseModel):
    """Una domanda del dataset di valutazione."""
    id: str
    question: str
    type: QuestionType
    expected_answer: Optional[str] = None
    gold_passages: list[str] = Field(default_factory=list)  # id di passaggio o prefissi (es. "reg_esami#art5")
    category: Optional[str] = None                           # es. "appelli", "prova finale"
    notes: Optional[str] = None


class SufficiencyJudgment(BaseModel):
    verdict: str                                  # sufficient | insufficient | ambiguous
    rationale: str = ""
    supporting: list[str] = Field(default_factory=list)  # etichette dei passaggi utili
    missing: str = ""
    clarification_question: str = ""


class RAGResponse(BaseModel):
    """Tutto ciò che serve per valutare e per l'analisi degli errori."""
    question_id: Optional[str] = None
    question: str
    config: str
    decision: Decision
    answer: str
    citations: list[str] = Field(default_factory=list)        # etichette citate, es. ["P1","P3"]
    cited_passage_ids: list[str] = Field(default_factory=list)
    retrieved: list[RetrievedPassage] = Field(default_factory=list)
    sufficiency: Optional[SufficiencyJudgment] = None
    raw_outputs: dict[str, str] = Field(default_factory=dict)
    latency_s: float = 0.0
    usage: dict[str, int] = Field(default_factory=dict)
