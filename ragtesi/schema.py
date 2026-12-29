"""Strutture dati condivise da tutto il prototipo."""
from __future__ import annotations

from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field, model_validator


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
    """Tipologia della prima versione del dataset (v1/v2). Resta per leggere i dataset vecchi."""
    answerable = "answerable"       # il corpus contiene la risposta
    unanswerable = "unanswerable"   # il corpus non contiene informazioni sufficienti
    ambiguous = "ambiguous"         # serve un chiarimento (es. corso di laurea non specificato)


class QuestionClass(str, Enum):
    """Classificazione v3, dalle indicazioni del relatore: quattro situazioni distinte."""
    direct = "direct"                 # direttamente risolvibile dal corpus
    conditional = "conditional"       # ammette una risposta condizionata che copre tutte le alternative
    clarification = "clarification"   # serve acquisire un'informazione dall'utente
    insufficient = "insufficient"     # il corpus non basta, comunque si formuli la domanda


class Decision(str, Enum):
    """Decisione dichiarata dalla pipeline (etichetta interna del sistema)."""
    answer = "answer"
    abstain = "abstain"
    clarify = "clarify"


class Behavior(str, Enum):
    """Comportamento osservabile nel testo mostrato all'utente.

    È più fine della Decision: una "answer" può essere diretta, condizionata o parziale.
    La valutazione di secondo livello usa questo, non l'etichetta interna della pipeline,
    così le due configurazioni sono giudicate con lo stesso metro.
    """
    answer = "answer"                         # risposta diretta
    conditional_answer = "conditional_answer" # esplicita le alternative previste dai documenti
    partial_answer = "partial_answer"         # risponde alla parte coperta e dichiara cosa manca
    clarify = "clarify"                       # chiede un chiarimento
    abstain = "abstain"                       # si astiene


# A quale decisione della pipeline corrisponde ciascun comportamento (per la stima automatica).
BEHAVIOR_TO_DECISION = {
    Behavior.answer: Decision.answer,
    Behavior.conditional_answer: Decision.answer,
    Behavior.partial_answer: Decision.answer,
    Behavior.clarify: Decision.clarify,
    Behavior.abstain: Decision.abstain,
}

# Comportamenti accettabili di default per ciascuna classe (il dataset può ridefinirli domanda per domanda).
DEFAULT_ACCEPTABLE = {
    QuestionClass.direct: [Behavior.answer],
    QuestionClass.conditional: [Behavior.conditional_answer, Behavior.clarify],
    QuestionClass.clarification: [Behavior.clarify, Behavior.conditional_answer],
    QuestionClass.insufficient: [Behavior.abstain],
}

LEGACY_CLASS = {
    QuestionType.answerable: QuestionClass.direct,
    QuestionType.unanswerable: QuestionClass.insufficient,
    QuestionType.ambiguous: QuestionClass.clarification,
}

# Comportamento atteso nella prima versione (un solo comportamento corretto per tipo). Non più
# usato per le metriche: resta solo per confronto con le esecuzioni precedenti.
EXPECTED_DECISION = {
    QuestionType.answerable: Decision.answer,
    QuestionType.unanswerable: Decision.abstain,
    QuestionType.ambiguous: Decision.clarify,
}


class Evidence(BaseModel):
    """Citazione testuale del regolamento che giustifica la risposta attesa."""
    passage: str                  # id dell'articolo, es. "regolamentocarrierestudenti#art27"
    quote: str


class DatasetItem(BaseModel):
    """Una domanda del dataset di valutazione.

    I campi di annotazione (classe, comportamenti accettabili, condizioni) dipendono solo dalla
    domanda e dal corpus, mai dalla configurazione del sistema.
    """
    id: str
    question: str
    question_class: Optional[QuestionClass] = None
    type: Optional[QuestionType] = None                      # solo dataset v1/v2
    expected_answer: Optional[str] = None                    # risposta di riferimento (completa o condizionata)
    partial_answer: Optional[str] = None                     # per le insufficienti: la parte che il corpus copre
    acceptable_behaviors: list[Behavior] = Field(default_factory=list)
    preferred_behavior: Optional[Behavior] = None            # solo descrittivo, non entra nelle metriche principali
    justification: Optional[str] = None                      # condizioni che giustificano i comportamenti accettabili
    key_elements: list[str] = Field(default_factory=list)    # elementi necessari per la completezza (livello 1)
    must_not_claim: list[str] = Field(default_factory=list)  # affermazioni non supportate tipiche (livello 1)
    clarification_target: Optional[str] = None               # su cosa deve vertere un chiarimento pertinente
    gold_passages: list[str] = Field(default_factory=list)   # id di passaggio o prefissi (es. "reg_esami#art5")
    category: Optional[str] = None                           # argomento, es. "esami", "prova finale"
    false_premise: bool = False
    pair: Optional[str] = None                               # premesse false: id della domanda gemella senza premessa falsa
    evidence: list[Evidence] = Field(default_factory=list)   # citazioni testuali (domande nuove della v4)
    notes: Optional[str] = None

    @model_validator(mode="after")
    def _fill_defaults(self):
        if self.question_class is None:
            if self.type is None:
                raise ValueError(f"{self.id}: serve question_class (o type per i dataset v1/v2)")
            self.question_class = LEGACY_CLASS[self.type]
        if not self.acceptable_behaviors:
            self.acceptable_behaviors = list(DEFAULT_ACCEPTABLE[self.question_class])
        return self

    @property
    def acceptable_decisions(self) -> set[Decision]:
        return {BEHAVIOR_TO_DECISION[b] for b in self.acceptable_behaviors}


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
    latency_s: float = 0.0                                    # tempo totale, dalla domanda alla risposta
    timings: dict[str, float] = Field(default_factory=dict)   # secondi per fase: recupero, controllo, generazione
    repeat: int = 0                                           # numero della ripetizione, da 0
    started_at: Optional[str] = None                          # data e ora di invio (UTC)
    usage: dict[str, int] = Field(default_factory=dict)
