"""Prompt delle due configurazioni.

Il prompt di GENERAZIONE è identico nelle due configurazioni: la
configurazione B aggiunge solo la fase di CONTROLLO DELLE EVIDENZE prima della
generazione. Così la differenza misurata è attribuibile al controllo esplicito.
"""
from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field

from .schema import RetrievedPassage

ABSTAIN_MARKER = "[NON_RISPONDO]"

GENERATION_SYSTEM = f"""Sei un assistente che risponde a domande sui regolamenti dell'università usando \
esclusivamente i passaggi forniti.

Regole:
- Usa solo le informazioni contenute nei passaggi. Non aggiungere conoscenze esterne e non inventare.
- Cita ogni affermazione con l'etichetta del passaggio tra parentesi quadre, per esempio [P2].
- Rispondi in italiano, in modo conciso e completo rispetto alla domanda.
- Se i passaggi non contengono le informazioni necessarie, inizia la risposta con {ABSTAIN_MARKER} \
e spiega brevemente che cosa manca."""

SUFFICIENCY_SYSTEM = """Sei un valutatore. Devi decidere se i passaggi forniti contengono informazioni \
sufficienti per rispondere alla domanda in modo corretto e completo, senza conoscenze esterne.

Restituisci uno di questi verdetti:
- "sufficient": i passaggi contengono tutte le informazioni necessarie per rispondere.
- "insufficient": i passaggi non contengono la risposta, o la contengono solo in parte, o \
riguardano un caso diverso da quello chiesto.
- "ambiguous": la domanda ammette più interpretazioni con risposte diverse nei passaggi \
(per esempio dipende dal corso di laurea, dal tipo di esame o dall'anno di immatricolazione), \
quindi serve un chiarimento dall'utente.

Sii rigoroso: un passaggio sullo stesso argomento non basta se non risponde alla domanda specifica.
In "supporting" elenca le etichette dei passaggi che contengono le informazioni utili.
Se il verdetto è "ambiguous", scrivi in "clarification_question" la domanda da porre all'utente, in italiano.
Se il verdetto è "insufficient", descrivi in "missing" quale informazione manca."""


class SufficiencyOutput(BaseModel):
    """Schema imposto al modello nella fase di controllo (structured output)."""
    verdict: Literal["sufficient", "insufficient", "ambiguous"]
    rationale: str = Field(description="Motivazione breve del verdetto")
    supporting: list[str] = Field(description="Etichette dei passaggi utili, es. ['P1','P3']")
    missing: str = Field(description="Informazione mancante, se il verdetto è insufficient")
    clarification_question: str = Field(description="Domanda di chiarimento, se il verdetto è ambiguous")


def format_passages(retrieved: list[RetrievedPassage]) -> str:
    blocks = []
    for r in retrieved:
        p = r.passage
        header = f"[{r.label}] {p.title}"
        if p.section:
            header += f" — {p.section}"
        if p.page:
            header += f" (pag. {p.page})"
        blocks.append(f"{header}\n{p.text}")
    return "\n\n".join(blocks)


def user_prompt(question: str, retrieved: list[RetrievedPassage]) -> str:
    return f"PASSAGGI:\n\n{format_passages(retrieved)}\n\nDOMANDA: {question}"
