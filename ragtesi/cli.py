"""Riga di comando.

  ragtesi ingest                       # indicizza il corpus
  ragtesi ask "domanda" [--config evidence_check]
  ragtesi run --dataset data/datasets/demo.jsonl [--repeats 3] [--resume runs/<cartella>]
  ragtesi annotate runs/<cartella> --dataset data/datasets/demo.jsonl [--no-blind]
  ragtesi evaluate runs/<cartella> --dataset data/datasets/demo.jsonl [--annotations file.csv]
"""
from __future__ import annotations

import argparse
import json
import sys

from .config import load_config
from .evaluate import (automatic_metrics, export_annotation_sheet, load_dataset, load_runs,
                       manual_metrics, run_experiment)
from .ingest import ingest_dir, load_passages, save_passages
from .llm import make_llm
from .pipelines import CONFIGS, make_pipeline
from .repeats import repetition_metrics, run_info
from .retrieval import Retriever


def _setup(cfg):
    passages = load_passages(cfg["corpus"]["index_dir"])
    return Retriever.from_config(passages, cfg), make_llm(cfg)


def main(argv=None):
    ap = argparse.ArgumentParser(prog="ragtesi")
    ap.add_argument("--cfg", default="configs/default.yaml")
    sub = ap.add_subparsers(dest="cmd", required=True)

    sub.add_parser("ingest")
    a = sub.add_parser("ask"); a.add_argument("question"); a.add_argument("--config", default="both")
    r = sub.add_parser("retrieve"); r.add_argument("question"); r.add_argument("-k", type=int, default=None)
    rn = sub.add_parser("run"); rn.add_argument("--dataset", required=True)
    rn.add_argument("--configs", default="baseline,evidence_check"); rn.add_argument("--repeats", type=int, default=1)
    rn.add_argument("--workers", type=int, default=1,
                    help="domande in parallelo; lasciare 1 quando si misurano i tempi di risposta")
    rn.add_argument("--resume", default=None, metavar="CARTELLA",
                    help="completa un'esecuzione interrotta o con errori, senza rifare le risposte già salvate")
    rn.add_argument("--no-blind", action="store_true",
                    help="foglio di annotazione in chiaro (configurazione visibile, righe non mescolate)")
    an = sub.add_parser("annotate", help="rigenera il foglio di annotazione di un'esecuzione")
    an.add_argument("run_dir"); an.add_argument("--dataset", required=True)
    an.add_argument("--no-blind", action="store_true")
    ev = sub.add_parser("evaluate"); ev.add_argument("run_dir"); ev.add_argument("--dataset", required=True)
    ev.add_argument("--annotations", default=None)
    args = ap.parse_args(argv)
    cfg = load_config(args.cfg)

    if args.cmd == "ingest":
        c = cfg["corpus"]
        passages = ingest_dir(c["input_dir"], c.get("max_chars", 1500), c.get("overlap_chars", 200))
        out = save_passages(passages, c["index_dir"])
        docs = sorted({p.doc_id for p in passages})
        print(f"{len(passages)} passaggi da {len(docs)} documenti -> {out}")
        return

    if args.cmd == "retrieve":
        retriever = Retriever.from_config(load_passages(cfg["corpus"]["index_dir"]), cfg)
        for rp in retriever.retrieve(args.question, args.k):
            print(f"{rp.label} {rp.score:.4f} {rp.passage.id} | {rp.passage.section}")
        return

    if args.cmd == "ask":
        retriever, llm = _setup(cfg)
        names = list(CONFIGS) if args.config == "both" else [args.config]
        for n in names:
            resp = make_pipeline(n, retriever, llm).answer(args.question)
            print(f"\n=== {n} ({resp.decision.value}) ===\n{resp.answer}")
            if resp.sufficiency:
                print(f"[controllo evidenze: {resp.sufficiency.verdict} — {resp.sufficiency.rationale}]")
            print("Fonti:", ", ".join(f"{r.label}={r.passage.id}" for r in resp.retrieved))
        return

    if args.cmd == "run":
        retriever, llm = _setup(cfg)
        dataset = load_dataset(args.dataset)
        pipes = {n: make_pipeline(n, retriever, llm) for n in args.configs.split(",")}
        try:
            out = run_experiment(pipes, dataset, cfg["run"]["output_dir"], args.repeats, args.workers,
                                 info=run_info(cfg, args.dataset, retriever, llm), resume=args.resume)
        except ValueError as e:
            sys.exit(str(e))
        missing = sum("error" in json.loads(l) for n in pipes for l in open(out / f"{n}.jsonl", encoding="utf-8"))
        if missing:
            print(f"\nATTENZIONE: {missing} risposte in errore. Per rifare solo quelle, ripeti il comando "
                  f"aggiungendo: --resume {out}")
        sheet = export_annotation_sheet(dataset, out, blind=not args.no_blind)
        print(f"\nRisultati in {out}\nFoglio di annotazione: {sheet}")
        return

    if args.cmd == "annotate":
        sheet = export_annotation_sheet(load_dataset(args.dataset), args.run_dir, blind=not args.no_blind)
        print(f"Foglio di annotazione: {sheet}")
        return

    if args.cmd == "evaluate":
        dataset = load_dataset(args.dataset)
        report = {name: {**automatic_metrics(dataset, resps), **repetition_metrics(dataset, resps)}
                  for name, resps in load_runs(args.run_dir).items()}
        if args.annotations:
            for name, m in manual_metrics(args.annotations, dataset).items():
                report.setdefault(name, {})["manuale"] = m
        json.dump(report, sys.stdout, ensure_ascii=False, indent=2)
        print()
        return


if __name__ == "__main__":
    main()
