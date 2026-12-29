"""Dataset v4 (sviluppo + finale) e ripetizioni delle prove."""
import json
import re
from collections import Counter
from pathlib import Path

import pytest

from ragtesi.cli import main
from ragtesi.evaluate import automatic_metrics, load_dataset, load_runs, run_experiment
from ragtesi.pipelines import cited_labels
from ragtesi.repeats import category, repetition_metrics
from ragtesi.schema import Behavior, DatasetItem, Decision, Passage, QuestionClass, RAGResponse, RetrievedPassage

ROOT = Path(__file__).resolve().parents[1]
DEV = load_dataset(ROOT / "data/datasets/unipd_v4_sviluppo.jsonl")
FINAL = load_dataset(ROOT / "data/datasets/unipd_v4_finale.jsonl")


def _norm(s):
    return re.sub(r"\s+", " ", s.replace("’", "'").replace("“", '"').replace("”", '"')).strip()


def test_distribution_requested_by_the_supervisor():
    assert Counter(category(i) for i in DEV + FINAL) == {
        "direct": 25, "false_premise": 20, "conditional": 10, "clarification": 10, "insufficient": 25}


def test_final_set_has_no_question_already_seen():
    seen = load_dataset(ROOT / "data/datasets/unipd_v3.jsonl")
    assert {i.id for i in seen} <= {i.id for i in DEV}
    assert not {i.id for i in DEV} & {i.id for i in FINAL}
    assert not {i.question.lower() for i in DEV} & {i.question.lower() for i in FINAL}


@pytest.mark.parametrize("ds", [DEV, FINAL])
def test_every_false_premise_has_its_own_twin_in_the_same_set(ds):
    ids = {i.id: i for i in ds}
    false = [i for i in ds if i.false_premise]
    assert all(i.pair in ids and not ids[i.pair].false_premise for i in false)
    assert len({i.pair for i in false}) == len(false)


def test_new_questions_are_complete_and_quotes_are_in_the_regulations():
    articles = {}
    for line in open(ROOT / "data/index_unipd/passages.jsonl", encoding="utf-8"):
        p = json.loads(line)
        articles[p["id"].rsplit("#", 1)[0]] = _norm(p["article_text"])
    old = {i.id for i in load_dataset(ROOT / "data/datasets/unipd_v3.jsonl")}
    for i in DEV + FINAL:
        assert all(g in articles for g in i.gold_passages), i.id
        if i.id in old:
            continue
        assert i.justification and i.key_elements, i.id
        assert {e.passage for e in i.evidence} == set(i.gold_passages), i.id
        for e in i.evidence:
            assert _norm(e.quote) in articles[e.passage], (i.id, e.quote)
        if i.question_class == QuestionClass.insufficient:
            assert (Behavior.partial_answer in i.acceptable_behaviors) == bool(i.partial_answer), i.id
        else:
            assert i.expected_answer and i.evidence, i.id


class FakePipe:
    def __init__(self, name, fail_on=()):
        self.name, self.fail_on, self.calls = name, set(fail_on), []

    def answer(self, question, question_id=None):
        self.calls.append(question_id)
        if question_id in self.fail_on:
            raise RuntimeError("servizio non disponibile")
        return RAGResponse(question_id=question_id, question=question, config=self.name,
                           decision=Decision.answer, answer="Sì [P1].", latency_s=1.0)


ITEMS = [DatasetItem(id=x, question=x, question_class="direct") for x in "abc"]


def test_resume_only_sends_missing_answers(tmp_path):
    out = run_experiment({"A": FakePipe("A", "b"), "B": FakePipe("B")}, ITEMS, tmp_path, repeats=2)
    assert len(load_runs(out)["A"]) == 4
    a, b = FakePipe("A"), FakePipe("B")
    run_experiment({"A": a, "B": b}, ITEMS, tmp_path, repeats=2, resume=out)
    assert a.calls == ["b", "b"] and b.calls == []
    assert [(r.repeat, r.question_id) for r in load_runs(out)["A"]] == [(n, q) for n in (0, 1) for q in "abc"]


def test_resume_refuses_different_conditions(tmp_path):
    out = run_experiment({"A": FakePipe("A")}, ITEMS, tmp_path, info={"modello": "x"})
    with pytest.raises(ValueError, match="modello"):
        run_experiment({"A": FakePipe("A")}, ITEMS, tmp_path, info={"modello": "y"}, resume=out)


def test_configs_alternate(tmp_path):
    log = []

    class P(FakePipe):
        def answer(self, q, question_id=None):
            log.append(self.name)
            return super().answer(q, question_id)
    run_experiment({"A": P("A"), "B": P("B")}, ITEMS, tmp_path, repeats=2)
    assert "".join(log) == "ABBAAB" + "BAABBA"


def test_repetition_and_pair_metrics():
    ds = [DatasetItem(id="v", question="v", question_class="direct"),
          DatasetItem(id="f", question="f", question_class="direct", false_premise=True, pair="v")]

    def r(q, rep, dec, t):
        return RAGResponse(question_id=q, question=q, config="B", decision=dec, answer="Sì.", latency_s=t, repeat=rep)
    m = repetition_metrics(ds, [r("v", 0, Decision.answer, 1), r("f", 0, Decision.abstain, 2),
                                r("v", 1, Decision.answer, 3), r("f", 1, Decision.answer, 10)])
    assert m["ripetizioni"]["comportamento_accettabile_stimato_%"]["min"] == 50.0
    assert m["ripetizioni"]["domande_con_decisione_variabile"] == {"f": ["abstain", "answer"]}
    assert m["tempi"]["mediana_s"] == 2.5 and m["tempi"]["per_ripetizione"]["ripetizione_1"]["max_s"] == 2
    p = m["coppie_premessa_falsa"]
    assert p["confronti"] == 2 and p["astensioni_con_premessa_falsa_%"] == 50.0
    assert p["astensioni_sulla_gemella_senza_premessa_falsa_%"] == 0.0
    assert p["si_astiene_solo_con_premessa_falsa"] == ["f"]


def test_run_and_evaluate_from_command_line(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(ROOT)
    cfg = (ROOT / "configs/default.yaml").read_text(encoding="utf-8")
    cfg = re.sub(r"index_dir:.*", f"index_dir: {(tmp_path / 'idx').as_posix()}", cfg)
    cfg = re.sub(r"output_dir:.*", f"output_dir: {(tmp_path / 'runs').as_posix()}", cfg)
    (tmp_path / "c.yaml").write_text(cfg, encoding="utf-8")
    base = ["--cfg", str(tmp_path / "c.yaml")]
    main(base + ["ingest"])
    main(base + ["run", "--dataset", "data/datasets/demo.jsonl", "--repeats", "3"])
    out = next((tmp_path / "runs").iterdir())
    info = json.loads((out / "run_info.json").read_text(encoding="utf-8"))
    assert info["ripetizioni"] == 3 and info["modello"] == "mock" and info["recupero_effettivo"]
    n = len(load_dataset("data/datasets/demo.jsonl"))
    row = json.loads((out / "evidence_check.jsonl").read_text(encoding="utf-8").splitlines()[-1])
    assert row["repeat"] == 2 and row["started_at"] and {"recupero", "controllo"} <= set(row["timings"])
    capsys.readouterr()
    main(base + ["evaluate", str(out), "--dataset", "data/datasets/demo.jsonl"])
    rep = json.loads(capsys.readouterr().out)
    assert rep["baseline"]["n_risposte"] == 3 * n and rep["baseline"]["ripetizioni"]["numero"] == 3


def test_citations_with_article_reference_are_recognised():
    assert cited_labels("Sì [P1, Art. 27 c. 13]. No [P2] [P1, P3]. [NON_RISPONDO]") == ["P1", "P2", "P3"]
    assert cited_labels("Vedi [P4, classe L-P01].") == ["P4"]


def test_retrieval_reports_any_and_all_reference_articles():
    ps = [RetrievedPassage(passage=Passage(id="d#art1", doc_id="d", title="d", text="x"), score=1, rank=1)]
    r = RAGResponse(question_id="q", question="q", config="A", decision=Decision.answer, answer="Sì.", retrieved=ps)
    m = automatic_metrics([DatasetItem(id="q", question="q", question_class="direct",
                                       gold_passages=["d#art1", "d#art2"])], [r])["recupero"]
    assert m["recall@k"] == 100.0 and m["recall@k_tutti_gli_articoli"] == 0.0
