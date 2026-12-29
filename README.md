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
python -m ragtesi --cfg configs/unipd_claude.yaml run --dataset data/datasets/unipd_v4_sviluppo.jsonl --repeats 3

# 5. metriche automatiche, poi anche quelle manuali dopo aver compilato annotazione.csv
python -m ragtesi --cfg configs/unipd_claude.yaml evaluate runs/<cartella> --dataset data/datasets/unipd_v3.jsonl
python -m ragtesi --cfg configs/unipd_claude.yaml evaluate runs/<cartella> --dataset data/datasets/unipd_v3.jsonl --annotations runs/<cartella>/annotazione.csv
```

Negli ultimi due comandi il dataset deve essere lo stesso usato per l'esecuzione.

## Ripetere le prove

- Il dataset v4 è diviso in due file (vedi `data/datasets/DATASET_V4.md`): `unipd_v4_sviluppo.jsonl` per provare
  e correggere il prototipo, `unipd_v4_finale.jsonl` **solo** per la valutazione finale.
- `--repeats 3` ripete ogni domanda tre volte per configurazione. A e B si alternano domanda per domanda, così un
  rallentamento del servizio non pesa su una sola delle due.
- Di ogni risposta si salvano il tempo totale (`latency_s`), quello di ogni fase (`timings`: recupero, controllo,
  generazione) e l'ora di invio. Il tempo comprende gli eventuali nuovi tentativi automatici della libreria: per questo
  conviene riportare la mediana. Per tempi puliti lasciare `--workers 1` (il valore predefinito).
- `run_info.json`, nella cartella dell'esecuzione, registra modello, impostazioni, recupero usato davvero, versione del
  codice e impronte di dataset, indice e prompt.
- Le risposte si salvano appena arrivano. Se la prova si interrompe o alcune risposte vanno in errore, ripetere lo stesso
  comando con `--resume runs/<cartella>`: invia solo quelle mancanti, e si rifiuta se le condizioni sono cambiate.
- `evaluate` riporta anche la variabilità tra ripetizioni, le domande con decisione non stabile, i tempi e il
  confronto tra le coppie con e senza premessa falsa. Sono stime automatiche: non dicono se la premessa è stata
  davvero corretta, cosa che si giudica nel foglio di annotazione.

## Recupero dell'articolo intero

Con `retrieval.expand: article` (attivo in `configs/unipd_claude.yaml`) la ricerca avviene sui
passaggi, ma al modello si passa l'articolo intero da cui provengono, una sola volta per articolo.
Evita le astensioni dovute a passaggi troncati. Con `expand: none` si torna ai soli passaggi.

## Formato del dataset

Una domanda per riga. Formato v3 (`data/datasets/unipd_v3.jsonl`, descritto in `DATASET_V3.md`):

```json
{"id": "m01", "question": "...", "question_class": "direct | conditional | clarification | insufficient",
 "expected_answer": "...", "partial_answer": "...",
 "acceptable_behaviors": ["conditional_answer", "clarify"], "preferred_behavior": "conditional_answer",
 "justification": "perché quei comportamenti sono accettabili", "key_elements": ["..."],
 "must_not_claim": ["..."], "clarification_target": "...",
 "gold_passages": ["regolamentodidatticoateneo#art10"], "category": "esami", "false_premise": false}
```

La v4 aggiunge `pair` (per le premesse false, l'id della domanda gemella) ed `evidence` (le frasi del regolamento).

Comportamenti: `answer`, `conditional_answer`, `partial_answer`, `clarify`, `abstain`. Se
`acceptable_behaviors` manca si usano i valori di default della classe. I dataset v1/v2 con il
campo `type` (`answerable | unanswerable | ambiguous`) si leggono ancora.

`gold_passages` accetta l'id completo di un passaggio o un prefisso (documento#articolo).
Gli id si vedono con il comando `retrieve` o in `data/index*/passages.jsonl`.

## Cosa viene misurato

I criteri completi sono in `data/datasets/CRITERI_VALUTAZIONE.md`. In breve, due livelli separati:

1. **Correttezza documentale**: risposta corretta, completa, supportata dai passaggi citati.
2. **Adeguatezza del comportamento**: il comportamento osservato nel testo (non l'etichetta
   interna della pipeline) è tra quelli accettabili per la domanda.

Automatico, per ciascuna configurazione:
- **Recupero**: recall@k (trovato almeno uno degli articoli di riferimento, oppure tutti) e MRR.
- **Comportamento (stima)**: decisione accettabile per classe, astensioni su risolvibili,
  risposte su domande insufficienti, matrice classe × decisione.
- **Citazioni**: risposte con citazione, citazioni che puntano a un passaggio gold.
- **Costo**: latenza e token.

Manuale (`annotazione.csv`, prodotto alla cieca: righe mescolate e configurazione nascosta in
`chiave_annotazione.csv`): `L1_corretta`, `L1_completa`, `L1_supportata`,
`L2_comportamento_osservato`, tipo di errore. Il foglio contiene già un comportamento e un errore
suggeriti, da confermare. `ragtesi annotate` rigenera il foglio di un'esecuzione.

Ogni risposta salvata in `runs/<data>/<config>.jsonl` contiene i passaggi recuperati con
punteggio e rango, il verdetto del controllo con motivazione, gli output grezzi del modello
e i token usati: tutto ciò che serve per l'analisi degli errori.

## Note metodologiche

- Sui modelli Claude attuali la temperatura non è impostabile, quindi le risposte non sono
  perfettamente deterministiche: usare `--repeats` e riportare la variabilità.
- Anche il `baseline` può astenersi spontaneamente (marcatore `[NON_RISPONDO]` nel prompt):
  così il confronto misura l'effetto del controllo *esplicito* rispetto alla sola istruzione.
- Il corpus `data/corpus_demo` è un testo **fittizio**, usato solo dai test.
