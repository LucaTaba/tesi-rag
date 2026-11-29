"""Esecuzione degli esperimenti e calcolo delle metriche.

Metriche automatiche (non richiedono annotazione):
- Recupero: recall@k e MRR dei passaggi gold.
- Decisione: matrice di confusione atteso/effettivo (rispondere, astenersi, chiedere chiarimenti),
  tasso di risposta sulle domande risolvibili, tasso di risposte date su domande non risolvibili.
- Citazioni: risposte con almeno una citazione, citazioni che puntano a un passaggio gold.

Metriche manuali (dal foglio di annotazione CSV):
- Correttezza, completezza, fondamento nei passaggi citati, tipo di errore.
"""
from __future__ import annotations

import csv
import json
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

from .schema import EXPECTED_DECISION, DatasetItem, Decision, QuestionType, RAGResponse


# ---------------------------------------------------------------- dataset / run

def load_dataset(path: str | Path) -> list[DatasetItem]:
    with open(path, encoding="utf-8") as f:
        return [DatasetItem(**json.loads(l)) for l in f if l.strip() and not l.startswith("//")]


def _answer_one(pipe, name, item, rep) -> dict:
    try:
        r = pipe.answer(item.question, question_id=item.id)
        rec = json.loads(r.model_dump_json())
    except Exception as e:  # un errore su una domanda non deve fermare l'esperimento
        rec = {"question_id": item.id, "question": item.question, "config": name, "error": repr(e)}
    rec["repeat"] = rep
    print(f"[{name}] {item.id} (rip. {rep}) -> {rec.get('decision', 'ERRORE')}", flush=True)
    return rec


def run_experiment(pipelines: dict, dataset: list[DatasetItem], output_dir: str | Path,
                   repeats: int = 1, workers: int = 1) -> Path:
    """Esegue ogni configurazione su tutto il dataset.

    Con workers > 1 le domande vengono inviate in parallelo (le chiamate al modello
    sono indipendenti); l'ordine nel file di output resta quello del dataset.
    """
    from concurrent.futures import ThreadPoolExecutor

    out = Path(output_dir) / datetime.now().strftime("%Y%m%d-%H%M%S")
    out.mkdir(parents=True, exist_ok=True)
    jobs = [(rep, item) for rep in range(repeats) for item in dataset]
    for name, pipe in pipelines.items():
        with ThreadPoolExecutor(max_workers=max(1, workers)) as ex:
            records = list(ex.map(lambda j: _answer_one(pipe, name, j[1], j[0]), jobs))
        with open(out / f"{name}.jsonl", "w", encoding="utf-8") as f:
            for rec in records:
                f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    return out


def load_runs(run_dir: str | Path) -> dict[str, list[RAGResponse]]:
    runs = {}
    for p in sorted(Path(run_dir).glob("*.jsonl")):
        rows = [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()]
        runs[p.stem] = [RAGResponse(**{k: v for k, v in r.items() if k != "repeat"})
                        for r in rows if "error" not in r]
    return runs


# ---------------------------------------------------------------- helper

def _matches_gold(passage_id: str, gold: list[str]) -> bool:
    """Un gold può essere un id completo o un prefisso (es. 'regesami#art5')."""
    return any(passage_id == g or passage_id.startswith(g + "#") or passage_id.startswith(g + "_")
               for g in gold)


def gold_rank(resp: RAGResponse, gold: list[str]) -> int | None:
    for r in resp.retrieved:
        if _matches_gold(r.passage.id, gold):
            return r.rank
    return None


def suggest_error_type(item: DatasetItem, resp: RAGResponse) -> str:
    """Prima classificazione automatica dell'errore; va confermata a mano."""
    expected = EXPECTED_DECISION[item.type]
    retrieved_gold = gold_rank(resp, item.gold_passages) is not None if item.gold_passages else None
    if resp.decision == expected:
        if item.type == QuestionType.answerable and retrieved_gold is False:
            return "da verificare: risposta senza passaggio gold recuperato"
        return ""
    if item.type == QuestionType.answerable:
        if retrieved_gold is False:
            return "recupero"
        return "decisione: astensione indebita" if resp.decision == Decision.abstain else "decisione: chiarimento non necessario"
    if item.type == QuestionType.unanswerable:
        return "decisione: risposta non supportata" if resp.decision == Decision.answer else "decisione: chiarimento invece di astensione"
    return "decisione: chiarimento mancato"


# ---------------------------------------------------------------- metriche

def _pct(n, d):
    return round(100.0 * n / d, 1) if d else None


def automatic_metrics(dataset: list[DatasetItem], responses: list[RAGResponse]) -> dict:
    items = {i.id: i for i in dataset}
    resp = [r for r in responses if r.question_id in items]
    conf = defaultdict(Counter)
    for r in resp:
        conf[items[r.question_id].type.value][r.decision.value] += 1

    with_gold = [r for r in resp if items[r.question_id].gold_passages]
    ranks = [gold_rank(r, items[r.question_id].gold_passages) for r in with_gold]
    by_type = lambda t: [r for r in resp if items[r.question_id].type == t]
    ans, unans, amb = by_type(QuestionType.answerable), by_type(QuestionType.unanswerable), by_type(QuestionType.ambiguous)
    answered = [r for r in resp if r.decision == Decision.answer]
    cited = [r for r in answered if r.citations]
    cited_gold = [r for r in cited if items[r.question_id].gold_passages
                  and any(_matches_gold(pid, items[r.question_id].gold_passages) for pid in r.cited_passage_ids)]
    correct_decision = sum(r.decision == EXPECTED_DECISION[items[r.question_id].type] for r in resp)

    return {
        "n_risposte": len(resp),
        "recupero": {
            "recall@k": _pct(sum(x is not None for x in ranks), len(ranks)),
            "mrr": round(sum(1 / x for x in ranks if x) / len(ranks), 3) if ranks else None,
        },
        "decisione": {
            "accuratezza_decisione_%": _pct(correct_decision, len(resp)),
            "risposte_su_risolvibili_%": _pct(sum(r.decision == Decision.answer for r in ans), len(ans)),
            "astensioni_su_non_risolvibili_%": _pct(sum(r.decision == Decision.abstain for r in unans), len(unans)),
            "risposte_su_non_risolvibili_%": _pct(sum(r.decision == Decision.answer for r in unans), len(unans)),
            "chiarimenti_su_ambigue_%": _pct(sum(r.decision == Decision.clarify for r in amb), len(amb)),
            "matrice_confusione": {k: dict(v) for k, v in conf.items()},
        },
        "citazioni": {
            "risposte_con_citazione_%": _pct(len(cited), len(answered)),
            "citazione_di_passaggio_gold_%": _pct(len(cited_gold), len([r for r in cited if items[r.question_id].gold_passages])),
        },
        "costo": {
            "latenza_media_s": round(sum(r.latency_s for r in resp) / len(resp), 2) if resp else None,
            "token_input_totali": sum(r.usage.get("input_tokens", 0) for r in resp),
            "token_output_totali": sum(r.usage.get("output_tokens", 0) for r in resp),
        },
    }


# ---------------------------------------------------------------- annotazione manuale

ANNOTATION_FIELDS = ["question_id", "config", "repeat", "tipo_domanda", "domanda", "risposta_attesa",
                     "decisione", "risposta", "passaggi_citati", "passaggio_gold_recuperato_rank",
                     "errore_suggerito",
                     # colonne da compilare a mano
                     "corretta (0/1)", "completa (0/1)", "supportata_dalle_citazioni (0/1)",
                     "tipo_errore (recupero/generazione/decisione/nessuno)", "note"]


def export_annotation_sheet(dataset: list[DatasetItem], run_dir: str | Path) -> Path:
    items = {i.id: i for i in dataset}
    out = Path(run_dir) / "annotazione.csv"
    with open(out, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=ANNOTATION_FIELDS)
        w.writeheader()
        for p in sorted(Path(run_dir).glob("*.jsonl")):
            for line in open(p, encoding="utf-8"):
                raw = json.loads(line)
                if "error" in raw or raw.get("question_id") not in items:
                    continue
                r = RAGResponse(**{k: v for k, v in raw.items() if k != "repeat"})
                it = items[r.question_id]
                w.writerow({
                    "question_id": it.id, "config": r.config, "repeat": raw.get("repeat", 0),
                    "tipo_domanda": it.type.value, "domanda": it.question,
                    "risposta_attesa": it.expected_answer or "", "decisione": r.decision.value,
                    "risposta": r.answer, "passaggi_citati": " | ".join(r.cited_passage_ids),
                    "passaggio_gold_recuperato_rank": gold_rank(r, it.gold_passages) or "",
                    "errore_suggerito": suggest_error_type(it, r),
                })
    return out


def manual_metrics(annotation_csv: str | Path) -> dict:
    rows = list(csv.DictReader(open(annotation_csv, encoding="utf-8")))
    out = {}
    for config in sorted({r["config"] for r in rows}):
        rs = [r for r in rows if r["config"] == config]
        answered = [r for r in rs if r["decisione"] == "answer"]

        def rate(col, subset):
            vals = [int(r[col]) for r in subset if r[col].strip() in ("0", "1")]
            return _pct(sum(vals), len(vals))

        unsupported = [r for r in answered if r["supportata_dalle_citazioni (0/1)"].strip() == "0"
                       or r["tipo_domanda"] == "unanswerable"]
        out[config] = {
            "risposte_date": len(answered),
            "corrette_%": rate("corretta (0/1)", answered),
            "complete_%": rate("completa (0/1)", answered),
            "supportate_%": rate("supportata_dalle_citazioni (0/1)", answered),
            "risposte_non_supportate_%_sul_totale": _pct(len(unsupported), len(rs)),
            "tipi_di_errore": dict(Counter(r["tipo_errore (recupero/generazione/decisione/nessuno)"].strip() or "non annotato"
                                           for r in rs)),
        }
    return out
