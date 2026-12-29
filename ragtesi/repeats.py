"""Misure sulle ripetizioni: variabilità, tempi di risposta, coppie con premessa falsa.

I valori sul comportamento sono la stessa stima automatica di evaluate.py, non l'annotazione
manuale. In particolare la stima vede se il sistema risponde o si astiene, non se ha davvero
corretto la premessa falsa: quello si giudica nel foglio di annotazione.
"""
from __future__ import annotations

import hashlib
import json
import platform
import statistics as st
import subprocess
from collections import defaultdict
from datetime import datetime, timezone
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path

from .evaluate import suggest_behavior
from .prompts import GENERATION_SYSTEM, SUFFICIENCY_SYSTEM
from .schema import DatasetItem, Decision, RAGResponse


# ---------------------------------------------------------------- condizioni della prova

def _sha(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _git(*args: str) -> str | None:
    try:
        return subprocess.run(["git", *args], capture_output=True, text=True, check=True,
                              cwd=Path(__file__).parent).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return None


def _version(pkg: str) -> str | None:
    try:
        return version(pkg)
    except PackageNotFoundError:
        return None


def run_info(cfg: dict, dataset_path: str, retriever, llm) -> dict:
    """Ciò che serve per ripetere la prova nelle stesse condizioni (salvato in run_info.json)."""
    index = Path(cfg["corpus"]["index_dir"]) / "passages.jsonl"
    return {
        "data": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "dataset": Path(dataset_path).as_posix(),
        "dataset_sha256": _sha(Path(dataset_path).read_text(encoding="utf-8")),
        "indice_sha256": _sha(index.read_text(encoding="utf-8")),
        "prompt_sha256": _sha(GENERATION_SYSTEM + SUFFICIENCY_SYSTEM),
        "modello": llm.name,
        "recupero_effettivo": retriever.mode,
        "cfg": cfg,
        "commit": _git("rev-parse", "HEAD"),
        "codice_modificato": bool(_git("status", "--porcelain", "--untracked-files=no")),
        "python": platform.python_version(),
        "anthropic_sdk": _version("anthropic"),
    }


# ---------------------------------------------------------------- misure

def category(item: DatasetItem) -> str:
    """Le cinque categorie indicate dal relatore: le premesse false sono separate dalle dirette."""
    return "false_premise" if item.false_premise else item.question_class.value


def _pct(flags: list[bool]) -> float | None:
    return round(100 * sum(flags) / len(flags), 1) if flags else None


def _spread(values: list[float]) -> dict:
    return {"media": round(st.mean(values), 1), "min": min(values), "max": max(values),
            "dev_std": round(st.stdev(values), 2) if len(values) > 1 else None}


def _times(rs: list[RAGResponse]) -> dict:
    t = [r.latency_s for r in rs]
    return {"mediana_s": round(st.median(t), 2), "media_s": round(st.mean(t), 2),
            "dev_std_s": round(st.stdev(t), 2) if len(t) > 1 else None, "min_s": min(t), "max_s": max(t)}


def repetition_metrics(dataset: list[DatasetItem], responses: list[RAGResponse]) -> dict:
    items = {i.id: i for i in dataset}
    resp = [r for r in responses if r.question_id in items]
    if not resp:
        return {}
    ok = lambda r: suggest_behavior(r) in items[r.question_id].acceptable_behaviors
    by_rep, by_q = defaultdict(list), defaultdict(list)
    for r in resp:
        by_rep[r.repeat].append(r)
        by_q[r.question_id].append(r)
    reps = sorted(by_rep)

    def per_rep(select):
        vals = [_pct([ok(r) for r in by_rep[n] if select(items[r.question_id])]) for n in reps]
        vals = [v for v in vals if v is not None]
        return _spread(vals) if vals else None

    cats = list(dict.fromkeys(category(i) for i in dataset))
    changed = {q: [r.decision.value for r in sorted(rs, key=lambda r: r.repeat)]
               for q, rs in by_q.items() if len({r.decision for r in rs}) > 1}
    phases = defaultdict(list)
    for r in resp:
        for phase, seconds in r.timings.items():
            phases[phase].append(seconds)

    return {
        "ripetizioni": {
            "numero": len(reps),
            "domande_con_ripetizioni_mancanti": sorted(i for i in items if len(by_q[i]) < len(reps)),
            "comportamento_accettabile_stimato_%": per_rep(lambda i: True),
            "per_categoria_%": {c: per_rep(lambda i, c=c: category(i) == c) for c in cats},
            "domande_con_decisione_sempre_uguale_%": (
                _pct([q not in changed for q in by_q]) if len(reps) > 1 else None),
            "domande_con_decisione_variabile": changed,
        },
        "tempi": {
            **_times(resp),
            "per_ripetizione": {f"ripetizione_{n + 1}": _times(by_rep[n]) for n in reps},
            "mediana_per_fase_s": {p: round(st.median(v), 3) for p, v in phases.items()},
        },
        "coppie_premessa_falsa": _pair_metrics(items, resp),
    }


def _pair_metrics(items: dict[str, DatasetItem], resp: list[RAGResponse]) -> dict | None:
    """Confronta, a parità di ripetizione, la domanda con premessa falsa e la sua gemella."""
    by_key = {(r.repeat, r.question_id): r for r in resp}
    rows = [(i.id, i.pair, by_key[rep, i.pair].decision, r.decision)
            for (rep, q), r in by_key.items() if (i := items[q]).pair and (rep, i.pair) in by_key]
    if not rows:
        return None
    abst = Decision.abstain
    return {
        "confronti": len(rows),
        "astensioni_sulla_gemella_senza_premessa_falsa_%": _pct([a == abst for *_, a, _ in rows]),
        "astensioni_con_premessa_falsa_%": _pct([b == abst for *_, b in rows]),
        "si_astiene_solo_con_premessa_falsa": sorted({f for f, _, a, b in rows if b == abst != a}),
        "si_astiene_solo_sulla_gemella": sorted({f for f, _, a, b in rows if a == abst != b}),
        "chiede_chiarimento_con_premessa_falsa": sorted({f for f, _, _, b in rows if b == Decision.clarify}),
    }
