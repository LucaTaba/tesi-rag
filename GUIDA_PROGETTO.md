# Guida al progetto `tesi-rag`

Questa guida spiega il prototipo in modo semplice: che cosa fa, come è fatto, perché è fatto così.
Serve per capirlo a fondo e per poterlo raccontare al relatore. Il codice è stato scritto con
l'aiuto di Claude; le scelte e le loro motivazioni sono descritte qui sotto.

---

## 1. L'idea in una pagina

**Il problema.** Un assistente che risponde a domande sui regolamenti universitari è utile solo se
è affidabile: deve rispondere quando il regolamento contiene la risposta, ma deve **astenersi**
quando la risposta non c'è e **chiedere un chiarimento** quando la domanda è ambigua (per esempio
quando la risposta dipende dal corso di laurea). Un assistente che inventa una risposta
plausibile è peggio di uno che dice "non lo so".

**Che cos'è un RAG.** RAG significa *Retrieval-Augmented Generation*: generazione aumentata dal recupero.
Invece di chiedere al modello linguistico di rispondere "a memoria", il sistema:

1. **recupera** dai documenti i passaggi più pertinenti alla domanda (come un motore di ricerca);
2. passa questi passaggi al modello insieme alla domanda;
3. il modello **genera** la risposta basandosi solo su quei passaggi, citandoli.

**La domanda di ricerca.** Un controllo *esplicito* della sufficienza delle evidenze riduce le
risposte non supportate? E quanto costa in termini di domande risolvibili a cui il sistema smette
di rispondere?

**L'esperimento.** Si confrontano due configurazioni che sono identiche in tutto tranne un punto:

| | Configurazione A: `baseline` | Configurazione B: `evidence_check` |
|---|---|---|
| Recupero dei passaggi | uguale | uguale |
| Controllo delle evidenze | no | **sì**: il modello giudica prima se i passaggi bastano |
| Generazione della risposta | stesso prompt | stesso prompt (solo se il controllo dice "sufficienti") |
| Possibili esiti | risponde, oppure si astiene da solo | risponde, si astiene, chiede un chiarimento |

Siccome cambia una cosa sola, le differenze nei risultati si possono attribuire al controllo.
È come un esperimento con gruppo di controllo e gruppo trattato.

---

## 2. Il percorso di una domanda

Prendiamo la domanda *"Entro quanti giorni posso rifiutare il voto?"*.

```
                    ┌──────────────────────────────┐
   PDF regolamenti ─▶│ 1. INGEST (una volta sola)   │─▶ 108 passaggi salvati in data/index_unipd/
                    └──────────────────────────────┘
                                   │
   domanda ─────────────────────────▼
                    ┌──────────────────────────────┐
                    │ 2. RECUPERO (BM25)           │─▶ i 5 articoli più pertinenti, etichettati P1..P5
                    └──────────────────────────────┘
                         │                    │
              Configurazione A         Configurazione B
                         │                    ▼
                         │      ┌──────────────────────────────┐
                         │      │ 3. CONTROLLO EVIDENZE (Claude)│─▶ sufficient / insufficient / ambiguous
                         │      └──────────────────────────────┘
                         │           │ sufficient     │ altrimenti
                         ▼           ▼                ▼
                    ┌──────────────────────┐   astensione o domanda di chiarimento
                    │ 4. GENERAZIONE (Claude)│─▶ risposta con citazioni [P1]
                    └──────────────────────┘
                                   │
                                   ▼
                    5. SALVATAGGIO di tutto in runs/<data>/<config>.jsonl
```

1. **Ingest.** I PDF vengono letti, ripuliti e divisi in passaggi seguendo gli articoli
   ("Art. 27 - Iscrizione alle prove…"). Si fa una volta sola.
2. **Recupero.** Il sistema confronta le parole della domanda con quelle dei passaggi e prende i
   più simili. Per la domanda di esempio, il primo risultato è l'Art. 27 del Regolamento carriere.
   Al modello viene passato l'articolo intero.
3. **Controllo (solo configurazione B).** Claude legge domanda e articoli e restituisce un giudizio
   strutturato: verdetto, motivazione, passaggi utili, informazione mancante, eventuale domanda di
   chiarimento.
4. **Generazione.** Claude scrive la risposta usando solo gli articoli forniti e citandoli:
   *"Entro 7 giorni dalla pubblicazione dell'esito, con l'apposita procedura online [P1]."*
5. **Salvataggio.** Per ogni domanda si salva tutto: passaggi recuperati con punteggi, verdetto del
   controllo, risposta, citazioni, token usati e tempi. Serve per l'analisi degli errori.

---

## 3. I file, uno per uno

```
ragtesi/
  schema.py      le "schede" dei dati (passaggio, domanda del dataset, risposta)
  ingest.py      lettura dei PDF e divisione in passaggi
  retrieval.py   ricerca dei passaggi pertinenti
  prompts.py     le istruzioni date a Claude
  llm.py         il collegamento a Claude (e un modello finto per i test)
  pipelines.py   le due configurazioni A e B
  evaluate.py    esecuzione dell'esperimento e calcolo delle metriche
  cli.py         i comandi da terminale (ingest, retrieve, ask, run, evaluate)
configs/         le impostazioni (quale corpus, quanti passaggi, quale modello)
data/corpus/     i PDF dei regolamenti UniPD
data/datasets/   le domande di valutazione
tests/           controlli automatici che il programma funzioni
```

### `schema.py`: le schede dei dati

Definisce la forma delle informazioni che girano nel programma. Le più importanti:

- **`Passage`**: un pezzo di regolamento, con un identificativo leggibile
  (`regolamentocarrierestudenti#art27#3` = documento, articolo, pezzo numero 3), il titolo
  dell'articolo, la pagina, il testo e il testo dell'articolo intero.
- **`DatasetItem`**: una domanda del dataset, con classe (`direct`, `conditional`,
  `clarification`, `insufficient`), risposta attesa, comportamenti accettabili con le condizioni
  che li giustificano e articoli di riferimento ("gold").
- **`RAGResponse`**: tutto quello che il sistema ha prodotto per una domanda.

C'è anche la tabella dei comportamenti accettabili di default per ogni classe (dal dataset v3,
dopo il parere del relatore, una domanda può avere più comportamenti corretti):

```python
DEFAULT_ACCEPTABLE = {
    QuestionClass.direct: [Behavior.answer],                                   # rispondere
    QuestionClass.conditional: [Behavior.conditional_answer, Behavior.clarify], # alternative o chiarimento
    QuestionClass.clarification: [Behavior.clarify, Behavior.conditional_answer],
    QuestionClass.insufficient: [Behavior.abstain],  # + risposta parziale dove il dataset la prevede
}
```

### `ingest.py`: dai PDF ai passaggi

1. **Estrazione del testo** con la libreria `pypdfium2`. Con un'altra libreria (`pypdf`) alcune
   parole venivano spezzate ("co ntinuità"), quindi è stata scartata.
2. **Pulizia**: si tolgono numeri di pagina, righe dell'indice ("Art. 5 ........ 7"), spazi
   speciali e parole spezzate a fine riga.
3. **Divisione per articoli**: un'espressione regolare riconosce le righe che iniziano con
   "Art. N" o "Articolo N".

   ```python
   ARTICLE_RE = re.compile(r"^\s*(Art(?:icolo|\.)?\s*\d+...)", re.MULTILINE)
   ```
4. **Articoli lunghi**: se un articolo supera 1500 caratteri viene diviso in pezzi con 200
   caratteri di sovrapposizione, così una frase a cavallo tra due pezzi non va persa.

**Perché per articoli?** I regolamenti sono già organizzati così: ogni articolo tratta un tema.
Dividere per articolo dà passaggi con un senso compiuto e citazioni leggibili ("Art. 27"),
invece di blocchi di lunghezza fissa tagliati a caso.

### `retrieval.py`: la ricerca

Usa **BM25**, l'algoritmo classico dei motori di ricerca. Dà un punteggio a ogni passaggio in base
a quante parole della domanda contiene, pesando di più le parole rare (come "rifiutare") e meno
quelle comuni (come "studente").

Prima del confronto le parole vengono normalizzate: minuscole, senza accenti, senza parole vuote
("il", "di", "che") e con le desinenze accorciate, così "esami" ed "esame" diventano uguali.

Sono previste altre due modalità:
- **embedding** (`dense`): un modello che trasforma frasi in vettori e trova passaggi *simili nel
  significato* anche con parole diverse ("tasse" ↔ "contribuzione"). È opzionale perché richiede
  un'installazione pesante;
- **ibrido** (`hybrid`): unisce le due classifiche con la *Reciprocal Rank Fusion*, un metodo
  semplice che premia i passaggi in alto in entrambe.

**Espansione all'articolo** (`expand: article`): la ricerca avviene sui pezzi, ma a Claude si passa
l'articolo intero da cui il pezzo proviene. È stata introdotta dopo il primo esperimento, perché in
due casi il pezzo recuperato era tagliato proprio sulla frase utile.

### `prompts.py`: le istruzioni date a Claude

**Prompt di generazione** (uguale nelle due configurazioni):

> Sei un assistente che risponde a domande sui regolamenti dell'università usando esclusivamente i
> passaggi forniti. Usa solo le informazioni contenute nei passaggi. Non aggiungere conoscenze
> esterne e non inventare. Cita ogni affermazione con l'etichetta del passaggio, per esempio [P2].
> […] Se i passaggi non contengono le informazioni necessarie, inizia la risposta con
> `[NON_RISPONDO]` e spiega brevemente che cosa manca.

Perché così:
- "solo i passaggi" e "non inventare" sono la richiesta minima di qualunque RAG serio, quindi la
  baseline è un confronto *onesto*, non un avversario debole;
- le citazioni `[P1]` permettono di verificare se la risposta è supportata;
- il marcatore `[NON_RISPONDO]` permette di contare automaticamente quando la baseline si astiene
  da sola.

**Prompt di controllo delle evidenze** (solo configurazione B): chiede a Claude di fare il
*valutatore* e di scegliere tra tre verdetti:

- `sufficient`: i passaggi contengono tutto il necessario;
- `insufficient`: la risposta manca, è parziale o riguarda un caso diverso;
- `ambiguous`: la risposta cambia secondo un'informazione non data (corso, anno, tipo di esame).

Contiene anche la frase *"un passaggio sullo stesso argomento non basta se non risponde alla
domanda specifica"*, perché l'errore tipico è scambiare "parla dello stesso tema" con
"risponde alla domanda".

La risposta del controllo è **strutturata**: Claude deve compilare uno schema fisso (verdetto,
motivazione, passaggi utili, informazione mancante, domanda di chiarimento). Così il verdetto si
legge senza ambiguità e si può analizzare per ogni domanda.

### `llm.py`: il collegamento a Claude

- **`AnthropicLLM`** chiama Claude attraverso la libreria ufficiale `anthropic`. Il modello è
  **Claude Sonnet 5.5** (indicato in `configs/unipd_claude.yaml`) con sforzo di ragionamento `medium`. La chiave API viene letta dalla
  variabile d'ambiente `ANTHROPIC_API_KEY` e non è mai scritta nel codice.
- **`MockLLM`** è un modello finto e gratuito che serve solo ai test automatici, per verificare
  che il programma funzioni senza spendere nulla.

Nota metodologica: su questo modello la *temperatura* non si può fissare, quindi le risposte
possono variare un po' da un'esecuzione all'altra. Per questo è prevista l'opzione `--repeats`
per ripetere l'esperimento e misurare la variabilità.

### `pipelines.py`: le due configurazioni

Il cuore dell'esperimento, molto corto. La configurazione B **eredita** tutto dalla A e aggiunge
solo il controllo:

```python
class EvidenceCheckRAG(BaselineRAG):
    def answer(self, question, question_id=None):
        retrieved = self.retriever.retrieve(question)            # stesso recupero di A
        check = self.llm.generate_structured(SUFFICIENCY_SYSTEM, # controllo esplicito
                                             user_prompt(question, retrieved),
                                             SufficiencyOutput)
        if check.verdict == "sufficient":
            ... = self._generate(question, retrieved)           # stessa generazione di A
        elif check.verdict == "ambiguous":
            decision, text = Decision.clarify, check.clarification_question
        else:
            decision, text = Decision.abstain, ABSTAIN_TEXT
```

### `evaluate.py`: l'esperimento e le metriche

- `run_experiment` fa girare entrambe le configurazioni su tutte le domande, alternandole, e salva
  ogni risposta appena arriva, con i tempi. Si può ripetere ogni domanda più volte (`--repeats`).
- `automatic_metrics` calcola le misure che non richiedono un giudizio umano:
  - **recupero**: *recall@k* (l'articolo giusto è tra quelli recuperati?) e *MRR* (in che posizione);
  - **comportamento (stima)**: quante volte la decisione del sistema è tra quelle accettabili,
    per classe di domanda (matrice classe × decisione);
  - **citazioni**: quante risposte citano un passaggio, e quante citano quello giusto;
  - **costo**: tempi e token.
- `export_annotation_sheet` produce `annotazione.csv`, un foglio da compilare a mano **alla cieca**
  (righe mescolate, configurazione nascosta in `chiave_annotazione.csv`). Le colonne seguono i due
  livelli di valutazione: *corretta*, *completa*, *supportata* (livello 1) e *comportamento
  osservato* (livello 2), più il *tipo di errore*. Contiene già un comportamento e un **errore
  suggeriti** calcolati in automatico:
  - risolvibile, articolo giusto non recuperato e il sistema si astiene → errore di **recupero**;
  - risolvibile, articolo recuperato ma il sistema si astiene → **astensione indebita** (decisione);
  - corpus insufficiente ma il sistema risponde → **risposta non supportata**;
  - condizionata, ma il sistema sceglie un solo caso → **risposta non condizionata**;
  - comportamento giusto ma contenuto sbagliato → errore di **generazione** (si vede solo
    con l'annotazione manuale).
- `manual_metrics` calcola i due livelli separatamente e il loro incrocio. I criteri sono spiegati
  in `data/datasets/CRITERI_VALUTAZIONE.md`.

Queste tre categorie corrispondono alla terza sottodomanda della tesi (analisi degli errori).

### `cli.py`: i comandi

| Comando | Cosa fa |
|---|---|
| `ingest` | legge i PDF e crea i passaggi |
| `retrieve "domanda"` | mostra quali articoli trova, senza chiamare Claude (gratis) |
| `ask "domanda"` | fa rispondere entrambe le configurazioni a una domanda |
| `run --dataset ...` | esegue l'esperimento su tutto il dataset |
| `evaluate runs/...` | calcola le metriche di un'esecuzione |

---

## 4. Il dataset

Ogni domanda è una riga JSON:

```json
{"id": "a05", "question": "Entro quanti giorni posso rifiutare il voto di un esame?",
 "type": "answerable", "expected_answer": "Entro 7 giorni dalla pubblicazione dell'esito…",
 "gold_passages": ["regolamentocarrierestudenti#art27"], "category": "esami"}
```

Versione attuale: v4, 90 domande divise tra sviluppo (48) e valutazione finale (42), descritta in
`DATASET_V4.md`. Contiene senza modifiche la v3 (44 domande, `unipd_v3.jsonl`): 20 direttamente risolvibili (di cui 3 con
**premessa falsa**, come "ho 10 giorni per rifiutare il voto…" quando sono 7), 5 con risposta
condizionata, 3 che richiedono un chiarimento, 16 con corpus insufficiente (11 delle quali ammettono
una risposta parziale corretta). Ogni domanda indica i comportamenti accettabili e le condizioni che
li giustificano. La v3 nasce dal parere del relatore sulla v2; i dettagli sono in `DATASET_V3.md`
e i criteri di valutazione su due livelli in `CRITERI_VALUTAZIONE.md`.

Il corpus contiene due documenti ufficiali UniPD: il Regolamento didattico di Ateneo
(D.R. 5091/2025) e il Regolamento delle carriere delle studentesse e degli studenti (in vigore dal
13/01/2026). Le fonti esatte sono in `data/corpus/FONTI.md`.

---

## 5. Scelte fatte e alternative scartate

| Scelta | Perché | Alternativa scartata |
|---|---|---|
| Un solo ateneo, ambito esami e titolo | corpus controllabile, annotazione fattibile a mano | più atenei: più generale ma molto più lavoro di annotazione |
| Stesso recupero e stesso prompt di generazione in A e B | isolare l'effetto del controllo | ottimizzare separatamente le due configurazioni |
| Baseline con istruzione "non inventare" e possibilità di astenersi | confronto onesto, come richiesto dal relatore | baseline "ingenua" senza istruzioni, che renderebbe il controllo vincente in modo scontato |
| Divisione per articoli | passaggi con senso compiuto, citazioni leggibili | blocchi di lunghezza fissa |
| BM25 come ricerca di base | semplice, spiegabile, gratuito, deterministico | solo embedding: migliori sui sinonimi ma meno trasparenti e più pesanti da installare |
| Articolo intero passato al modello | evita risposte mancate per pezzi troncati (visto nel primo esperimento) | solo i pezzi recuperati |
| Controllo con output strutturato | verdetto leggibile e analizzabile | chiedere al modello un testo libero da interpretare |
| Stesso modello per controllo e generazione | una variabile in meno | modello più piccolo per il controllo (possibile esperimento futuro) |
| Python con poche librerie, senza framework (LangChain ecc.) | codice corto, ogni passaggio visibile e spiegabile | framework RAG: più veloci da usare ma nascondono i dettagli |

---

## 6. Cosa è emerso dal primo esperimento (30 domande)

- **La baseline si astiene già su tutte le domande non risolvibili.** L'istruzione "non inventare"
  basta per le domande facili, quindi l'ipotesi non era verificabile: da qui il dataset v2 con
  domande più insidiose.
- **Sulle ambigue le configurazioni differiscono davvero**: B chiede chiarimenti, A risponde
  elencando tutti i casi. Va deciso se una risposta che copre tutti i casi conti come corretta.
- **Le due risolvibili mancate erano errori di recupero**, non di decisione: da qui l'espansione
  all'articolo intero.
- **Costo**: circa 1,5 $ in tutto; B è più lenta (6,1 s contro 4,2 s a domanda) e usa quasi il
  doppio dei token in ingresso.

---

## 7. Domande che il relatore potrebbe fare

**"Perché non avete usato un framework come LangChain?"**
Per avere un codice corto e completamente spiegabile. Ogni fase (ricerca, controllo, generazione)
è una funzione di poche righe che si può leggere e modificare. In un esperimento controllato è
importante sapere esattamente che cosa fa il sistema.

**"Il confronto è equo? La baseline non è troppo debole?"**
No, è volutamente forte: ha la stessa ricerca, lo stesso prompt di generazione, l'istruzione di non
inventare e la possibilità di astenersi. Infatti nel primo esperimento si è astenuta su tutte le
domande non risolvibili. L'unica differenza è il controllo esplicito.

**"Come fate a sapere se una risposta è supportata?"**
In due modi: in automatico si controlla se la risposta cita un passaggio e se quel passaggio è
quello giusto; a mano, nel foglio di annotazione, si verifica che il contenuto della risposta sia
davvero scritto nel passaggio citato.

**"Perché Claude e non un modello open source?"**
Per partire con un modello affidabile e concentrarsi sul metodo. Il codice separa il modello dal
resto (`llm.py`), quindi si può aggiungere un modello open source (per esempio via Ollama) senza
toccare le due configurazioni.

**"Le risposte cambiano a ogni esecuzione?"**
Un po', perché su questo modello non si può fissare la temperatura. Per questo l'esperimento si
può ripetere più volte (`--repeats 3`) e riportare la variabilità.

**"Come distinguete un errore di recupero da uno di generazione o di decisione?"**
Ogni risposta salva anche i passaggi recuperati. Se l'articolo giusto non c'era, è un errore di
recupero; se c'era ma il sistema si è astenuto, è un errore di decisione; se c'era e il sistema ha
risposto male, è un errore di generazione.

**"Come avete costruito il dataset? Non è di parte?"**
Le domande sono state scritte leggendo gli articoli su esami e prova finale, con la risposta attesa
e l'articolo di riferimento per ciascuna. Sono divise in tre tipi con proporzioni dichiarate. Il
rischio di parzialità esiste: per ridurlo si possono far scrivere o rivedere alcune domande da altri
studenti, oppure ricavarle da domande reali (FAQ, forum).

**"Quanto costa?"**
Circa 1,5 $ per 30 domande con entrambe le configurazioni. Il programma registra i token di ogni
chiamata, quindi il costo esatto si calcola per ogni esecuzione.

**"Che cosa è stato fatto con l'aiuto dell'IA?"**
Il codice del prototipo è stato scritto con l'aiuto di Claude. Le scelte di progetto, il dataset,
l'annotazione e l'interpretazione dei risultati vanno verificate e decise da me; questa guida
documenta il perché di ogni scelta.
