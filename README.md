# Prototipo RAG per regolamenti universitari (tesi)

Strumento sperimentale per confrontare due configurazioni di un assistente RAG
sui regolamenti dell'Università di Padova (esami e conseguimento del titolo):

| Configurazione | Comportamento |
|---|---|
| `baseline` | Recupera i passaggi e genera una risposta con citazioni `[P1]`, con l'istruzione di non inventare. |
| `evidence_check` | Stesso recupero e stesso prompt di generazione, più una fase esplicita che valuta se i passaggi sono sufficienti (`sufficient` / `insufficient` / `ambiguous`). Se non lo sono, si astiene o chiede un chiarimento. |

L'unica variabile sperimentale è la fase di controllo: corpus, chunking, recupero
e prompt di generazione sono identici nelle due configurazioni.

Per una spiegazione completa e non tecnica del progetto vedi [GUIDA_PROGETTO.md](GUIDA_PROGETTO.md).

## Struttura

```
ragtesi/
  ingest.py      estrazione testo (PDF/HTML/TXT) e chunking per articolo ("Art. N")
  retrieval.py   BM25 + embedding multilingue (e5), fusi con Reciprocal Rank Fusion
  prompts.py     prompt di generazione e di controllo delle evidenze
  pipelines.py   le due configurazioni
  llm.py         Claude (SDK anthropic) e un modello finto per i test
  evaluate.py    esecuzione esperimenti, metriche automatiche, foglio di annotazione
  cli.py         riga di comando
configs/         default.yaml (demo, modello finto) e unipd_claude.yaml
data/corpus/     qui vanno i PDF dei regolamenti UniPD
data/datasets/   dataset di valutazione in JSONL
tests/
```

## Installazione

```bash
python -m venv .venv && source .venv/bin/activate   # su Windows: .venv\Scripts\activate
pip install -e ".[anthropic,dense,dev]"
pytest                                              # verifica con il corpus di prova
```

Per usare Claude serve una chiave API: `export ANTHROPIC_API_KEY=...`
(su Windows PowerShell: `$env:ANTHROPIC_API_KEY="..."`).

## Uso

```bash
# 1. indicizza i regolamenti messi in data/corpus/
python -m ragtesi --cfg configs/unipd_claude.yaml ingest

# 2. controlla cosa recupera il sistema per una domanda
python -m ragtesi --cfg configs/unipd_claude.yaml retrieve "Entro quando posso rifiutare un voto?"

# 3. confronta le due configurazioni su una domanda
python -m ragtesi --cfg configs/unipd_claude.yaml ask "Entro quando posso rifiutare un voto?"

# 4. esegui l'esperimento sul dataset (ripetizioni per misurare la variabilità)
python -m ragtesi --cfg configs/unipd_claude.yaml run --dataset data/datasets/unipd_bozza.jsonl --repeats 3 --workers 4

# 5. metriche automatiche, poi anche quelle manuali dopo aver compilato annotazione.csv
python -m ragtesi --cfg configs/unipd_claude.yaml evaluate runs/<cartella> --dataset data/datasets/unipd.jsonl
python -m ragtesi --cfg configs/unipd_claude.yaml evaluate runs/<cartella> --dataset data/datasets/unipd.jsonl --annotations runs/<cartella>/annotazione.csv
```

## Recupero dell'articolo intero

Con `retrieval.expand: article` (attivo in `configs/unipd_claude.yaml`) la ricerca avviene sui
passaggi, ma al modello si passa l'articolo intero da cui provengono, una sola volta per articolo.
Evita le astensioni dovute a passaggi troncati. Con `expand: none` si torna ai soli passaggi.

## Formato del dataset

Una domanda per riga (`data/datasets/demo.jsonl` è un esempio):

```json
{"id": "q001", "question": "...", "type": "answerable | unanswerable | ambiguous",
 "expected_answer": "...", "gold_passages": ["regcarriere#art15"], "category": "esami", "notes": "..."}
```

`gold_passages` accetta l'id completo di un passaggio o un prefisso (documento#articolo).
Gli id si vedono con il comando `retrieve` o in `data/index*/passages.jsonl`.

Comportamento atteso: `answerable` → rispondere, `unanswerable` → astenersi,
`ambiguous` → chiedere un chiarimento.

## Cosa viene misurato

Automatico, per ciascuna configurazione:
- **Recupero**: recall@k e MRR dei passaggi gold (separa gli errori di recupero dagli altri).
- **Decisione**: matrice di confusione atteso/effettivo, tasso di risposta sulle domande
  risolvibili, risposte date su domande non risolvibili, chiarimenti sulle ambigue.
- **Citazioni**: risposte con citazione, citazioni che puntano a un passaggio gold.
- **Costo**: latenza e token.

Manuale (colonne da compilare in `annotazione.csv`): risposta corretta, completa,
supportata dai passaggi citati, tipo di errore (recupero / generazione / decisione).
Il foglio contiene già un *errore suggerito* calcolato automaticamente da confermare.

Ogni risposta salvata in `runs/<data>/<config>.jsonl` contiene i passaggi recuperati con
punteggio e rango, il verdetto del controllo con motivazione, gli output grezzi del modello
e i token usati: tutto ciò che serve per l'analisi degli errori.

## Note metodologiche

- Sui modelli Claude attuali la temperatura non è impostabile, quindi le risposte non sono
  perfettamente deterministiche: usare `--repeats` e riportare la variabilità.
- Anche il `baseline` può astenersi spontaneamente (marcatore `[NON_RISPONDO]` nel prompt):
  così il confronto misura l'effetto del controllo *esplicito* rispetto alla sola istruzione.
- Il corpus `data/corpus_demo` è un testo **fittizio**, usato solo dai test.
