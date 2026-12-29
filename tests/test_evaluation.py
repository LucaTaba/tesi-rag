"""Test dei criteri di valutazione su due livelli (dataset v3)."""
import csv
from pathlib import Path

from ragtesi.evaluate import (annotation_outcome, behavior_error, export_annotation_sheet,
                              load_dataset, manual_metrics, suggest_behavior)
from ragtesi.schema import Behavior, DatasetItem, Decision, QuestionClass, RAGResponse

ROOT = Path(__file__).resolve().parents[1]


def _resp(text, decision=Decision.answer, config="baseline", qid="m01"):
    return RAGResponse(question_id=qid, question="?", config=config, decision=decision, answer=text)


def test_v3_dataset_is_consistent():
    ds = load_dataset(ROOT / "data/datasets/unipd_v3.jsonl")
    ids = [i.id for i in ds]
    assert len(ids) == len(set(ids)) == 44
    for i in ds:
        assert i.acceptable_behaviors and i.justification
        if i.question_class == QuestionClass.insufficient:
            assert i.expected_answer is None
            # la risposta parziale è accettabile solo se il dataset ne indica il contenuto
            assert (Behavior.partial_answer in i.acceptable_behaviors) == bool(i.partial_answer)
        else:
            assert i.expected_answer and i.gold_passages
        if i.question_class in (QuestionClass.conditional, QuestionClass.clarification):
            assert {Behavior.clarify, Behavior.conditional_answer} <= set(i.acceptable_behaviors)
            assert i.clarification_target


def test_legacy_datasets_still_load():
    ds = load_dataset(ROOT / "data/datasets/unipd_v2.jsonl")
    m01 = next(i for i in ds if i.id == "m01")
    assert m01.question_class == QuestionClass.clarification


def test_behavior_suggestion_from_text():
    assert suggest_behavior(_resp("Il corso è trimestrale o semestrale?")) == Behavior.clarify
    assert suggest_behavior(_resp("Dipende: 10 giorni per il trimestrale [P1], 14 per il semestrale [P1].")) \
        == Behavior.conditional_answer
    assert suggest_behavior(_resp("Si paga un contributo per anno [P1]; l'importo non è indicato nei passaggi.")) \
        == Behavior.partial_answer
    assert suggest_behavior(_resp("Almeno 18/30 [P1].")) == Behavior.answer
    assert suggest_behavior(_resp("Non ho trovato...", Decision.abstain)) == Behavior.abstain


def test_conditional_answer_and_clarification_are_both_correct_for_m01():
    m01 = next(i for i in load_dataset(ROOT / "data/datasets/unipd_v3.jsonl") if i.id == "m01")
    assert behavior_error(m01, Behavior.conditional_answer) == ""
    assert behavior_error(m01, Behavior.clarify) == ""
    assert behavior_error(m01, Behavior.answer) == "risposta non condizionata (sceglie un caso)"
    assert behavior_error(m01, Behavior.abstain) == "astensione indebita"


def test_undue_and_unsupported_answers_are_distinct():
    item = DatasetItem(id="x", question="Quanto costa?", question_class="insufficient")
    row = {"comportamento_suggerito": "answer", "L1_supportata (0/1/NA)": "1"}
    o = annotation_outcome(row, item)
    assert o["undue"] and not o["unsupported"] and not o["l2_ok"]
    assert o["error"] == "risposta indebita"
    # una risposta non supportata può esserci anche su una domanda risolvibile
    direct = DatasetItem(id="y", question="Voto minimo?", question_class="direct")
    o = annotation_outcome({"comportamento_suggerito": "answer", "L1_supportata (0/1/NA)": "0"}, direct)
    assert o["unsupported"] and not o["undue"] and o["l2_ok"]


def test_partial_answer_on_solvable_question_is_incomplete():
    direct = DatasetItem(id="y", question="Voto minimo?", question_class="direct")
    assert behavior_error(direct, Behavior.partial_answer) == "risposta incompleta"


def test_blind_sheet_hides_config_and_metrics_rejoin(tmp_path):
    import json
    ds = load_dataset(ROOT / "data/datasets/unipd_v3.jsonl")
    a = _resp("Dipende: almeno 10 giorni per l'ordinamento trimestrale e 14 per il semestrale [P1].")
    b = _resp("Il tuo corso ha ordinamento trimestrale o semestrale?", Decision.clarify, "evidence_check")
    for r in (a, b):
        (tmp_path / f"{r.config}.jsonl").write_text(json.dumps(json.loads(r.model_dump_json())) + "\n",
                                                    encoding="utf-8")
    sheet = export_annotation_sheet(ds, tmp_path)
    header = sheet.read_text(encoding="utf-8").splitlines()[0].split(",")
    assert "config" not in header and "decisione" not in header and "baseline" not in sheet.read_text()
    assert (tmp_path / "chiave_annotazione.csv").exists()
    # annotazione: entrambe le risposte sono corrette nel merito
    rows = list(csv.DictReader(open(sheet, encoding="utf-8")))
    for r in rows:
        r["L1_corretta (0/1/NA)"] = "1"
        if r["comportamento_suggerito"] != "clarify":
            r["L1_completa (0/1/NA)"] = r["L1_supportata (0/1/NA)"] = "1"
    with open(sheet, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    m = manual_metrics(sheet, ds)
    for config in ("baseline", "evidence_check"):
        assert m[config]["livello_2_adeguatezza_comportamento"]["adeguato_%"] == 100.0
        assert m[config]["esito_pienamente_corretto_%"] == 100.0


def test_behavior_suggestion_avoids_false_partials():
    # "non sono riportati" qui è il contenuto della risposta, non una lacuna delle fonti
    assert suggest_behavior(_resp("No. Nel diploma non sono riportati il voto di laurea né i voti [P1].")) \
        == Behavior.answer
    assert suggest_behavior(_resp("Dopo otto anni; per i soli corsi non abilitanti dopo dieci [P1].")) \
        == Behavior.conditional_answer
    assert suggest_behavior(_resp("Dipende dal corso.", Decision.clarify, "evidence_check")) == Behavior.clarify
