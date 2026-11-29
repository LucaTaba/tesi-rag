import json
from pathlib import Path

from ragtesi.evaluate import automatic_metrics, export_annotation_sheet, load_dataset, load_runs, run_experiment
from ragtesi.ingest import ingest_dir
from ragtesi.llm import MockLLM
from ragtesi.pipelines import make_pipeline
from ragtesi.retrieval import Retriever
from ragtesi.schema import Decision

ROOT = Path(__file__).resolve().parents[1]


def _setup():
    passages = ingest_dir(ROOT / "data/corpus_demo")
    return passages, Retriever(passages, mode="bm25", top_k=3)


def test_ingest_splits_by_article():
    passages, _ = _setup()
    ids = [p.id for p in passages]
    assert "regolamentodemo#art2#1" in ids and "regolamentodemo#art5#1" in ids
    assert any(p.section and p.section.startswith("Art. 4") for p in passages)


def test_retrieval_finds_gold():
    _, r = _setup()
    top = r.retrieve("Entro quanti giorni posso rifiutare il voto?")
    assert top[0].passage.id.startswith("regolamentodemo#art4")


def test_two_configs_share_retrieval_and_differ_on_decision():
    _, r = _setup()
    llm = MockLLM()
    q = "Posso fare l'Erasmus durante il terzo anno?"
    a = make_pipeline("baseline", r, llm).answer(q)
    b = make_pipeline("evidence_check", r, llm).answer(q)
    assert [x.passage.id for x in a.retrieved] == [x.passage.id for x in b.retrieved]
    assert b.decision == Decision.abstain and b.sufficiency is not None


def test_end_to_end_experiment(tmp_path):
    _, r = _setup()
    llm = MockLLM()
    dataset = load_dataset(ROOT / "data/datasets/demo.jsonl")
    pipes = {n: make_pipeline(n, r, llm) for n in ("baseline", "evidence_check")}
    out = run_experiment(pipes, dataset, tmp_path)
    runs = load_runs(out)
    assert set(runs) == {"baseline", "evidence_check"}
    m = automatic_metrics(dataset, runs["evidence_check"])
    assert m["n_risposte"] == len(dataset) and m["recupero"]["recall@k"] is not None
    sheet = export_annotation_sheet(dataset, out)
    assert sheet.exists() and len(sheet.read_text(encoding="utf-8").splitlines()) == 2 * len(dataset) + 1


def test_article_expansion_returns_whole_articles():
    passages, _ = _setup()
    r = Retriever(passages, mode="bm25", top_k=2, expand="article")
    res = r.retrieve("Entro quanti giorni posso rifiutare il voto?")
    assert res[0].passage.id == "regolamentodemo#art4"
    assert "lode" in res[0].passage.text  # testo dell'intero articolo
    assert len({x.passage.id for x in res}) == len(res)
