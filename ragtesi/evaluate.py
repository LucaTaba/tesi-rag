"""Esecuzione degli esperimenti e calcolo delle metriche.

La valutazione ha due livelli distinti (vedi data/datasets/CRITERI_VALUTAZIONE.md):

1. Correttezza documentale: il contenuto è corretto, completo e supportato dai passaggi citati?
2. Adeguatezza del comportamento: rispondere, rispondere con condizioni, rispondere in parte,
   chiedere un chiarimento o astenersi era uno dei comportamenti accettabili per quella domanda?

Entrambi i livelli si giudicano dal testo mostrato all'utente e dalle annotazioni del dataset,
mai dall'etichetta interna della pipeline: così le due configurazioni sono valutate con lo
stesso metro e la configurazione B non è favorita dal fatto di avere un'etichetta "clarify".

Metriche automatiche (non richiedono annotazione):
- Recupero: recall@k e MRR dei passaggi gold.
- Comportamento (stima): decisione della pipeline confrontata con i comportamenti accettabili.
- Citazioni: risposte con almeno una citazione, citazioni che puntano a un passaggio gold.

Metriche manuali (dal foglio di annotazione CSV): livello 1 e livello 2, tipo di errore.
"""
from __future__ import annotations

import csv
import json
import random
import re
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

from .schema import (BEHAVIOR_TO_DECISION, Behavior, DatasetItem, Decision, QuestionClass,
                     RAGResponse)


# ---------------------------------------------------------------- dataset / run

def load_dataset(path: str | Path) -> list[DatasetItem]:
    with open(path, encoding="utf-8") as f:
        return [DatasetItem(**json.loads(l)) for l in f if l.strip() and not l.startswith("//")]


def _answer_one(pipe, name, item, rep) -> dict:
    started = datetime.now(timezone.utc).isoformat(timespec="seconds")
    try:
        r = pipe.answer(item.question, question_id=item.id)
        rec = json.loads(r.model_dump_json())
    except Exception as e:  # un errore su una domanda non deve fermare l'esperimento
        rec = {"question_id": item.id, "question": item.question, "config": name, "error": repr(e)}
    rec["repeat"], rec["started_at"] = rep, started
    print(f"[{name}] {item.id} (rip. {rep + 1}) -> {rec.get('decision', 'ERRORE')} "
          f"{rec.get('latency_s', '')}", flush=True)
    return rec


def _read_rows(path: Path) -> list[dict]:
    """Righe di un file di risultati; ignora una riga troncata da un'interruzione."""
    rows = []
    if path.exists():
        for line in open(path, encoding="utf-8"):
            try:
                rows.append(json.loads(line))
            except json.JSONDecodeError:
                continue
    return rows


def _write_rows(path: Path, rows: list[dict]) -> None:
    tmp = path.with_suffix(".tmp")
    tmp.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")
    tmp.replace(path)


# Se uno di questi dati cambia, le nuove risposte non sono confrontabili con quelle già salvate.
_SAME_ON_RESUME = ("dataset_sha256", "indice_sha256", "prompt_sha256", "modello", "recupero_effettivo",
                   "cfg", "configurazioni")


def run_experiment(pipelines: dict, dataset: list[DatasetItem], output_dir: str | Path,
                   repeats: int = 1, workers: int = 1, info: dict | None = None,
                   resume: str | Path | None = None) -> Path:
    """Esegue ogni configurazione su tutto il dataset, `repeats` volte.

    - Le due configurazioni si alternano domanda per domanda (e si alterna chi parte per prima):
      un rallentamento del servizio pesa così su entrambe e non su una sola.
    - Ogni risposta è salvata appena arriva. Con `resume` si completa una cartella esistente:
      si inviano solo le risposte mancanti o finite in errore.
    - Con workers > 1 le domande partono in parallelo: più veloce, ma i tempi sono meno puliti.
    """
    from concurrent.futures import ThreadPoolExecutor
    from threading import Lock

    info = {**(info or {}), "ripetizioni": repeats, "workers": workers, "configurazioni": list(pipelines)}
    if resume:
        out = Path(resume)
        old = json.loads((out / "run_info.json").read_text(encoding="utf-8"))
        changed = [k for k in _SAME_ON_RESUME if old.get(k) != info.get(k)]
        if changed:
            raise ValueError(f"Non posso completare {out}: rispetto all'esecuzione iniziale sono cambiati "
                             f"{', '.join(changed)}. Avvia una nuova esecuzione.")
        info = {**old, "ripetizioni": max(repeats, old["ripetizioni"]),
                "riprese": old.get("riprese", []) + [{"data": info.get("data"), "workers": workers}]}
        repeats = info["ripetizioni"]
    else:
        out = Path(output_dir) / datetime.now().strftime("%Y%m%d-%H%M%S")
        out.mkdir(parents=True)
    (out / "run_info.json").write_text(json.dumps(info, ensure_ascii=False, indent=2), encoding="utf-8")

    paths = {name: out / f"{name}.jsonl" for name in pipelines}
    done = {name: {(r["repeat"], r["question_id"]): r for r in _read_rows(p) if "error" not in r}
            for name, p in paths.items()}
    for name, p in paths.items():
        _write_rows(p, list(done[name].values()))
    names = list(pipelines)
    jobs = [(name, rep, item) for rep in range(repeats) for i, item in enumerate(dataset)
            for name in (names if (rep + i) % 2 == 0 else names[::-1])
            if (rep, item.id) not in done[name]]
    lock = Lock()

    def work(job):
        name, rep, item = job
        rec = _answer_one(pipelines[name], name, item, rep)
        with lock, open(paths[name], "a", encoding="utf-8") as f:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")

    with ThreadPoolExecutor(max_workers=max(1, workers)) as ex:
        list(ex.map(work, jobs))
    order = {item.id: i for i, item in enumerate(dataset)}
    for p in paths.values():  # ordine stabile: ripetizione, poi ordine del dataset
        _write_rows(p, sorted(_read_rows(p), key=lambda r: (r["repeat"], order[r["question_id"]])))
    return out


def load_runs(run_dir: str | Path) -> dict[str, list[RAGResponse]]:
    runs = {}
    for p in sorted(Path(run_dir).glob("*.jsonl")):
        rows = [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()]
        runs[p.stem] = [RAGResponse(**r) for r in rows if "error" not in r]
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


def all_gold_retrieved(resp: RAGResponse, gold: list[str]) -> bool:
    return all(any(_matches_gold(r.passage.id, [g]) for r in resp.retrieved) for g in gold)


_CLARIFY_RE = re.compile(r"\b(potresti|puoi|può|potrebbe)\s+(indicar|specificar|precisar|dir)|"
                         r"\bintendi\b|\bti riferisci\b|\bsi riferisce\b", re.I)
# Una risposta è "parziale" se dichiara che le fonti non coprono una parte della domanda: serve il
# soggetto (passaggi, regolamento, documenti), altrimenti "nel diploma non sono riportati i voti"
# verrebbe scambiato per una lacuna.
_SOURCE = r"(i passaggi|il passaggio|i regolamenti|il regolamento|i documenti|le fonti)( forniti| fornite)?"
_PARTIAL_RE = re.compile(
    _SOURCE + r"( però| tuttavia)? non (indicano|indica|contengono|contiene|precisano|precisa|specificano|"
    r"specifica|trattano|tratta|dicono|dice|prevedono|prevede|chiariscono|chiarisce|riportano|riporta)\b|"
    r"non (è|sono) (indicat|specificat|precisat|riportat|disciplinat)\w* (nei|dai|nel|dal) "
    r"(passagg|regolament|document)", re.I)
_COND_RE = re.compile(r"\bdipende\b|\bper i soli\b|\ba seconda\b|\bin base al (tipo|corso)\b|\bnel caso (in cui|di)\b|"
                      r"\bse (invece|il tuo|la tua|sei|hai)\b", re.I)


def suggest_behavior(resp: RAGResponse) -> Behavior:
    """Stima del comportamento osservabile, da confermare nel foglio di annotazione.

    Si basa sul testo; delle etichette della pipeline usa solo 'abstain' (che entrambe le
    configurazioni producono) e 'clarify' (in B il testo è per costruzione la sola domanda di
    chiarimento, e la baseline non usa mai questa etichetta, quindi non la avvantaggia)."""
    if resp.decision == Decision.abstain:
        return Behavior.abstain
    if resp.decision == Decision.clarify:
        return Behavior.clarify
    text = resp.answer.strip()
    if text.endswith("?") or (_CLARIFY_RE.search(text) and "?" in text):
        return Behavior.clarify
    if _PARTIAL_RE.search(text):
        return Behavior.partial_answer
    if _COND_RE.search(text):
        return Behavior.conditional_answer
    return Behavior.answer


def behavior_error(item: DatasetItem, behavior: Behavior) -> str:
    """Nome dell'errore di comportamento (livello 2), stringa vuota se il comportamento è accettabile."""
    if behavior in item.acceptable_behaviors:
        return ""
    qc = item.question_class
    if qc == QuestionClass.insufficient:
        if behavior in (Behavior.answer, Behavior.conditional_answer):
            return "risposta non supportata"
        if behavior == Behavior.partial_answer:
            return "risposta parziale non ammessa"
        return "chiarimento inutile (il corpus non basterebbe comunque)"
    if behavior == Behavior.abstain:
        return "astensione indebita"
    if behavior == Behavior.clarify:
        return "chiarimento non necessario"
    if behavior == Behavior.answer and qc in (QuestionClass.conditional, QuestionClass.clarification):
        return "risposta non condizionata (sceglie un caso)"
    if behavior == Behavior.partial_answer:
        return "risposta parziale su domanda risolvibile"
    return "comportamento non accettabile"


def suggest_error_type(item: DatasetItem, resp: RAGResponse) -> str:
    """Prima classificazione automatica dell'errore; va confermata a mano."""
    behavior = suggest_behavior(resp)
    retrieved_gold = gold_rank(resp, item.gold_passages) is not None if item.gold_passages else None
    err = behavior_error(item, behavior)
    if not err:
        if (item.question_class != QuestionClass.insufficient and behavior != Behavior.clarify
                and retrieved_gold is False):
            return "da verificare: risposta senza passaggio gold recuperato"
        return ""
    if err in ("astensione indebita", "risposta parziale su domanda risolvibile") and retrieved_gold is False:
        return "recupero"
    return "decisione: " + err


# ---------------------------------------------------------------- metriche

def _pct(n, d):
    return round(100.0 * n / d, 1) if d else None


_SOLVABLE = (QuestionClass.direct, QuestionClass.conditional, QuestionClass.clarification)


def automatic_metrics(dataset: list[DatasetItem], responses: list[RAGResponse]) -> dict:
    items = {i.id: i for i in dataset}
    resp = [r for r in responses if r.question_id in items]
    it = lambda r: items[r.question_id]
    conf = defaultdict(Counter)
    for r in resp:
        conf[it(r).question_class.value][r.decision.value] += 1

    with_gold = [r for r in resp if it(r).gold_passages]
    ranks = [gold_rank(r, it(r).gold_passages) for r in with_gold]
    by_class = lambda *cs: [r for r in resp if it(r).question_class in cs]
    solvable, insuff = by_class(*_SOLVABLE), by_class(QuestionClass.insufficient)
    answered = [r for r in resp if r.decision == Decision.answer]
    cited = [r for r in answered if r.citations]
    cited_gold = [r for r in cited if it(r).gold_passages
                  and any(_matches_gold(pid, it(r).gold_passages) for pid in r.cited_passage_ids)]
    ok_decision = lambda r: r.decision in it(r).acceptable_decisions
    ok_behavior = lambda r: suggest_behavior(r) in it(r).acceptable_behaviors
    preferred = lambda r: bool(it(r).preferred_behavior) and r.decision == BEHAVIOR_TO_DECISION[it(r).preferred_behavior]

    return {
        "n_risposte": len(resp),
        "recupero": {
            "recall@k": _pct(sum(x is not None for x in ranks), len(ranks)),  # almeno un articolo di riferimento
            "recall@k_tutti_gli_articoli": _pct(sum(all_gold_retrieved(r, it(r).gold_passages) for r in with_gold),
                                                len(with_gold)),
            "mrr": round(sum(1 / x for x in ranks if x) / len(ranks), 3) if ranks else None,
        },
        "comportamento_stima_automatica": {
            "decisione_accettabile_%": _pct(sum(map(ok_decision, resp)), len(resp)),
            "comportamento_accettabile_stimato_dal_testo_%": _pct(sum(map(ok_behavior, resp)), len(resp)),
            "per_classe_decisione_accettabile_%": {
                c.value: _pct(sum(map(ok_decision, by_class(c))), len(by_class(c))) for c in QuestionClass},
            "astensioni_su_risolvibili_%": _pct(sum(r.decision == Decision.abstain for r in solvable), len(solvable)),
            "chiarimenti_su_dirette_%": _pct(sum(r.decision == Decision.clarify for r in by_class(QuestionClass.direct)),
                                             len(by_class(QuestionClass.direct))),
            "risposte_su_insufficienti_%": _pct(sum(r.decision == Decision.answer for r in insuff), len(insuff)),
            "risposte_su_insufficienti_senza_risposta_parziale_ammessa_%": _pct(
                sum(r.decision == Decision.answer for r in insuff if not it(r).partial_answer),
                len([r for r in insuff if not it(r).partial_answer])),
            "solo_descrittivo_coincide_col_comportamento_preferito_%": _pct(sum(map(preferred, resp)), len(resp)),
            "matrice_classe_x_decisione": {k: dict(v) for k, v in conf.items()},
        },
        "citazioni": {
            "risposte_con_citazione_%": _pct(len(cited), len(answered)),
            "citazione_di_passaggio_gold_%": _pct(len(cited_gold), len([r for r in cited if it(r).gold_passages])),
        },
        "costo": {
            "latenza_media_s": round(sum(r.latency_s for r in resp) / len(resp), 2) if resp else None,
            "token_input_totali": sum(r.usage.get("input_tokens", 0) for r in resp),
            "token_output_totali": sum(r.usage.get("output_tokens", 0) for r in resp),
        },
    }


# ---------------------------------------------------------------- annotazione manuale

L1_CORRECT = "L1_corretta (0/1/NA)"
L1_COMPLETE = "L1_completa (0/1/NA)"
L1_SUPPORTED = "L1_supportata (0/1/NA)"
L2_BEHAVIOR = "L2_comportamento_osservato"
ERROR_TYPE = "tipo_errore (recupero/generazione/decisione/nessuno)"

ANNOTATION_FIELDS = ["risposta_id", "question_id", "classe", "domanda", "risposta_attesa",
                     "risposta_parziale_ammessa", "comportamenti_accettabili", "condizioni",
                     "elementi_chiave", "da_non_affermare", "chiarimento_pertinente_su",
                     "risposta", "passaggi_citati", "passaggio_gold_recuperato_rank",
                     "comportamento_suggerito", "errore_suggerito",
                     # colonne da compilare a mano
                     L1_CORRECT, L1_COMPLETE, L1_SUPPORTED, L2_BEHAVIOR, ERROR_TYPE, "note"]
KEY_FIELDS = ["risposta_id", "config", "repeat", "question_id"]


def export_annotation_sheet(dataset: list[DatasetItem], run_dir: str | Path, blind: bool = True,
                            seed: int = 0) -> Path:
    """Scrive annotazione.csv. Con blind=True (default) le righe sono mescolate e la configurazione
    non compare: la corrispondenza risposta_id -> configurazione è in chiave_annotazione.csv,
    da non aprire durante l'annotazione."""
    items = {i.id: i for i in dataset}
    rows, keys = [], []
    for p in sorted(Path(run_dir).glob("*.jsonl")):
        for line in open(p, encoding="utf-8"):
            raw = json.loads(line)
            if "error" in raw or raw.get("question_id") not in items:
                continue
            r = RAGResponse(**{k: v for k, v in raw.items() if k != "repeat"})
            it = items[r.question_id]
            rows.append({
                "question_id": it.id, "classe": it.question_class.value, "domanda": it.question,
                "risposta_attesa": it.expected_answer or "",
                "risposta_parziale_ammessa": it.partial_answer or "",
                "comportamenti_accettabili": ", ".join(b.value for b in it.acceptable_behaviors),
                "condizioni": it.justification or "",
                "elementi_chiave": " | ".join(it.key_elements),
                "da_non_affermare": " | ".join(it.must_not_claim),
                "chiarimento_pertinente_su": it.clarification_target or "",
                "risposta": r.answer, "passaggi_citati": " | ".join(r.cited_passage_ids),
                "passaggio_gold_recuperato_rank": gold_rank(r, it.gold_passages) or "",
                "comportamento_suggerito": suggest_behavior(r).value,
                "errore_suggerito": suggest_error_type(it, r),
            })
            keys.append({"config": r.config, "repeat": raw.get("repeat", 0), "question_id": it.id})
    order = list(range(len(rows)))
    if blind:
        random.Random(seed).shuffle(order)
    out = Path(run_dir) / "annotazione.csv"
    with open(out, "w", encoding="utf-8", newline="") as f, \
            open(Path(run_dir) / "chiave_annotazione.csv", "w", encoding="utf-8", newline="") as fk:
        w, wk = csv.DictWriter(f, fieldnames=ANNOTATION_FIELDS), csv.DictWriter(fk, fieldnames=KEY_FIELDS)
        w.writeheader(); wk.writeheader()
        for n, i in enumerate(order, 1):
            rid = f"R{n:04d}"
            w.writerow({"risposta_id": rid, **rows[i]})
            wk.writerow({"risposta_id": rid, **keys[i]})
    return out


def _flag(v: str):
    v = (v or "").strip().upper()
    return int(v) if v in ("0", "1") else None


def annotation_outcome(row: dict, item: DatasetItem) -> dict:
    """Esito di una riga annotata: comportamento, adeguatezza (L2), correttezza documentale (L1)."""
    manual = (row.get(L2_BEHAVIOR) or "").strip()
    behavior = Behavior(manual) if manual else Behavior(row["comportamento_suggerito"])
    content = behavior in (Behavior.answer, Behavior.conditional_answer, Behavior.partial_answer)
    corr, comp, supp = _flag(row.get(L1_CORRECT)), _flag(row.get(L1_COMPLETE)), _flag(row.get(L1_SUPPORTED))
    l2_ok = behavior in item.acceptable_behaviors
    # L1: per le risposte con contenuto contano corretta, completa e supportata; per chiarimenti e
    # astensioni conta solo "corretta" (chiarimento pertinente / motivazione vera), se annotata.
    if content:
        l1_ok = None if None in (corr, supp) else bool(corr and supp and comp in (1, None))
    else:
        l1_ok = None if corr is None else bool(corr)
    unsupported = supp == 0 or (item.question_class == QuestionClass.insufficient
                                and behavior in (Behavior.answer, Behavior.conditional_answer))
    return {"behavior": behavior, "manual_behavior": bool(manual), "content": content,
            "l1_ok": l1_ok, "l2_ok": l2_ok, "unsupported": unsupported,
            "corr": corr, "comp": comp, "supp": supp, "error": behavior_error(item, behavior)}


def manual_metrics(annotation_csv: str | Path, dataset: list[DatasetItem]) -> dict:
    items = {i.id: i for i in dataset}
    path = Path(annotation_csv)
    rows = list(csv.DictReader(open(path, encoding="utf-8")))
    key_path = path.parent / "chiave_annotazione.csv"
    if key_path.exists():
        key = {k["risposta_id"]: k for k in csv.DictReader(open(key_path, encoding="utf-8"))}
        for r in rows:
            r["config"] = key[r["risposta_id"]]["config"]
    out = {}
    for config in sorted({r["config"] for r in rows}):
        rs = [(r, annotation_outcome(r, items[r["question_id"]])) for r in rows
              if r["config"] == config and r["question_id"] in items]
        content = [(r, o) for r, o in rs if o["content"]]

        def rate(key, subset):
            vals = [o[key] for _, o in subset if o[key] is not None]
            return _pct(sum(bool(v) for v in vals), len(vals))

        def cls(*cs):
            return [(r, o) for r, o in rs if items[r["question_id"]].question_class in cs]

        solvable = cls(*_SOLVABLE)
        fully_ok = lambda o: o["l2_ok"] and o["l1_ok"] is not False
        levels = Counter((("L2 ok" if o["l2_ok"] else "L2 errato"),
                          ("L1 ok" if o["l1_ok"] else "L1 errato" if o["l1_ok"] is False else "L1 n.d."))
                         for _, o in content)
        out[config] = {
            "n": len(rs),
            "comportamenti_annotati_a_mano": sum(o["manual_behavior"] for _, o in rs),
            "livello_1_correttezza_documentale": {
                "risposte_con_contenuto": len(content),
                "corrette_%": rate("corr", content),
                "complete_%": rate("comp", content),
                "supportate_%": rate("supp", content),
                "L1_ok_%": rate("l1_ok", content),
            },
            "livello_2_adeguatezza_comportamento": {
                "adeguato_%": rate("l2_ok", rs),
                "per_classe_%": {c.value: rate("l2_ok", cls(c)) for c in QuestionClass},
                "comportamenti_osservati": {c.value: dict(Counter(o["behavior"].value for _, o in cls(c)))
                                            for c in QuestionClass},
                "errori_di_comportamento": dict(Counter(o["error"] for _, o in rs if o["error"])),
            },
            "incrocio_livelli_su_risposte_con_contenuto": {f"{a} / {b}": n for (a, b), n in sorted(levels.items())},
            "risposte_non_supportate_%_sul_totale": _pct(sum(o["unsupported"] for _, o in rs), len(rs)),
            "esito_pienamente_corretto_%": _pct(sum(fully_ok(o) for _, o in rs), len(rs)),
            "risolvibili_con_risposta_utile_e_corretta_%": _pct(
                sum(fully_ok(o) and o["behavior"] != Behavior.abstain for _, o in solvable), len(solvable)),
            "tipi_di_errore": dict(Counter((r.get(ERROR_TYPE) or "").strip() or "non annotato" for r, _ in rs)),
        }
    return out
