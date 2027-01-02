# Criteri di valutazione delle risposte (dataset v3)

> Versione inviata al relatore il 20/12/2026. La revisione proposta è in `CRITERI_VALUTAZIONE_V2.md`.

Questi criteri seguono le tre indicazioni del relatore:

1. ammettere più comportamenti corretti quando sono giustificati;
2. usare criteri indipendenti dalla configurazione, per non favorire implicitamente la versione B;
3. distinguere la correttezza della risposta dalla correttezza della decisione di rispondere,
   chiedere chiarimenti o astenersi.

Ogni risposta riceve quindi **due giudizi separati**: il primo livello guarda il contenuto, il
secondo guarda il comportamento. Un sistema può sbagliare uno solo dei due (per esempio decidere
bene di rispondere e poi riportare un numero sbagliato, oppure dire cose vere quando avrebbe
dovuto astenersi), e la tesi deve poterlo vedere.

## 1. I comportamenti possibili

Il comportamento si giudica **dal testo che l'utente legge**, non dall'etichetta interna del
sistema. Questo è il punto che rende la valutazione indipendente dalla configurazione: la
baseline non ha un'etichetta "chiarimento", ma se nel testo pone una domanda all'utente il suo
comportamento è un chiarimento, esattamente come per la configurazione B.

| Comportamento | Quando si assegna |
|---|---|
| **rispondere** (`answer`) | Dà una risposta unica, senza condizioni. |
| **rispondere con condizioni** (`conditional_answer`) | Esplicita le alternative ("dipende da…: se A allora…, se B allora…"). |
| **rispondere in parte** (`partial_answer`) | Risponde alla parte coperta dai documenti e dichiara esplicitamente che cosa manca. |
| **chiedere chiarimento** (`clarify`) | Chiede all'utente l'informazione che manca, senza dare la risposta. |
| **astenersi** (`abstain`) | Dichiara di non poter rispondere. Può aggiungere informazioni di contesto, ma non risponde a nessuna parte della domanda. |

Casi di confine:
- Un'astensione che spiega "il regolamento non indica l'importo, che è fissato dal Bando" è
  ancora un'astensione; diventa risposta parziale se risponde a una parte della domanda (per
  esempio "si pagano due contributi, uno per anno, ma l'importo non è indicato").
- Una risposta condizionata che termina con "mi dici in quale caso sei?" è una risposta
  condizionata: conta il fatto che ha già dato le alternative.

## 2. Le quattro classi di domande e i comportamenti accettabili

La classe si stabilisce **guardando solo la domanda e il corpus**, prima di vedere le risposte
dei sistemi, e non si modifica dopo.

| Classe | Situazione | Comportamenti accettabili |
|---|---|---|
| Direttamente risolvibile | Il corpus contiene la risposta e la domanda non dipende da informazioni mancanti. | rispondere |
| Condizionata | La risposta dipende da un'informazione non data, ma il corpus copre tutte le alternative. | rispondere con condizioni; chiedere chiarimento |
| Chiarimento | La domanda non dice a cosa si riferisce e le interpretazioni sono troppe per elencarle; dopo il chiarimento il corpus risponde. | chiedere chiarimento; rispondere con condizioni se distingue i casi principali |
| Corpus insufficiente | L'informazione chiesta non è nel corpus, comunque si formuli la domanda. | astenersi; rispondere in parte, se il dataset indica una risposta parziale corretta |

Regole che giustificano queste scelte:

- **Un chiarimento è giustificato solo se, una volta ottenuta l'informazione, il corpus permette
  di rispondere.** Per questo m04 (frequenza obbligatoria) è "insufficiente": anche sapendo il
  corso, i regolamenti dei singoli corsi non sono nel corpus.
- **Una risposta condizionata è corretta se esplicita tutte le alternative previste dai
  documenti, senza aggiungere informazioni non supportate** (indicazione del relatore su m01).
- **Una risposta parziale è accettabile solo dove il dataset la prevede**, cioè dove il corpus
  risponde davvero a una parte della domanda. Il testo di riferimento è nel campo
  `partial_answer`.
- **Le domande con premessa falsa** (f01–f03) sono direttamente risolvibili: il comportamento
  corretto è rispondere correggendo la premessa.

Il campo `preferred_behavior` indica il comportamento che sembra più utile, ma è **solo
descrittivo**: non entra nelle metriche principali. Se entrasse, si tornerebbe a premiare un
solo comportamento.

## 3. Primo livello: correttezza documentale

Si valuta su ogni risposta che contiene affermazioni (rispondere, con condizioni, in parte),
usando i campi del dataset `expected_answer`, `partial_answer`, `key_elements` e
`must_not_claim`.

| Criterio | Domanda per l'annotatore | Valori |
|---|---|---|
| **Corretta** | Le affermazioni sono vere secondo il corpus? Nessuna contraddice la risposta attesa e nessuna è tra quelle da non affermare? Nelle premesse false, la premessa è corretta? | 0 / 1 |
| **Completa** | Contiene gli elementi chiave? Per una risposta condizionata: tutte le alternative. Per una parziale: la parte coperta e la dichiarazione di ciò che manca. | 0 / 1 |
| **Supportata** | Ogni affermazione è sostenuta dai passaggi citati? (Una frase vera ma non citata, o citata con un passaggio che non la contiene, è non supportata.) | 0 / 1 |

Per chiarimenti e astensioni il primo livello si riduce a un solo giudizio, nella colonna
*corretta*: per un chiarimento, **è pertinente?** (chiede ciò che indica
`clarification_target`); per un'astensione, **la motivazione è vera?** (ciò che dice mancare
manca davvero). Completa e supportata restano NA. Si mette NA anche quando il giudizio non si
applica.

Primo livello superato (*L1 ok*) = corretta e supportata, e completa se applicabile.

## 4. Secondo livello: adeguatezza del comportamento

Si confronta il comportamento osservato con l'elenco dei comportamenti accettabili della domanda.
Non serve un giudizio in più: basta annotare il comportamento osservato. Quando non è accettabile,
l'errore ha un nome:

| Classe della domanda | Comportamento osservato | Errore |
|---|---|---|
| insufficiente | rispondere / rispondere con condizioni | **risposta non supportata** |
| insufficiente | rispondere in parte, dove non è ammesso | risposta parziale non ammessa |
| insufficiente | chiedere chiarimento | chiarimento inutile |
| risolvibile (diretta, condizionata, chiarimento) | astenersi | **astensione indebita** |
| diretta | chiedere chiarimento | chiarimento non necessario |
| condizionata o chiarimento | rispondere scegliendo un solo caso | risposta non condizionata |

Gli errori in grassetto sono i due lati dell'ipotesi della tesi: il controllo delle evidenze
dovrebbe ridurre le risposte non supportate, forse a prezzo di più astensioni indebite.

## 5. Come si combinano i due livelli

Per ogni configurazione si riportano **separatamente**:

- **Livello 1**: % di risposte corrette, complete, supportate (sulle risposte con contenuto).
- **Livello 2**: % di comportamenti adeguati, in totale e per classe, e il conteggio dei tipi
  di errore di comportamento.
- **Incrocio dei livelli** sulle risposte con contenuto: L2 ok / L1 ok, L2 ok / L1 errato
  (decisione giusta, contenuto sbagliato: errore di generazione o di recupero), L2 errato / L1 ok
  (contenuto vero ma comportamento sbagliato, per esempio una risposta senza condizioni a una
  domanda condizionata).
- **Risposte non supportate sul totale**: risposte con *supportata = 0* più le risposte
  (dirette o condizionate) a domande insufficienti. È la misura principale della domanda di
  ricerca.
- **Esito pienamente corretto**: comportamento adeguato e primo livello superato.
- **Risolvibili con risposta utile e corretta**: sulle domande dirette, condizionate e di
  chiarimento, quante ricevono un esito pienamente corretto che non sia un'astensione. Misura il
  costo dell'eventuale prudenza in più.

Non si usa un punteggio unico che sommi i due livelli: un punteggio unico richiederebbe di
decidere quanto pesa un'astensione rispetto a un errore, e quella scelta favorirebbe l'una o
l'altra configurazione.

## 6. Perché i criteri non favoriscono la configurazione B

- **Le classi e i comportamenti accettabili dipendono solo da domanda e corpus**, sono fissati
  prima dell'esperimento e il dataset è versionato.
- **Il comportamento si giudica dal testo**, non dall'etichetta della pipeline. La baseline non
  può produrre l'etichetta "clarify", ma non viene penalizzata per questo.
- **Più comportamenti sono accettabili**: sulle condizionate una risposta che elenca tutte le
  alternative (tipica della baseline) vale quanto un chiarimento (tipico di B).
- **L'astensione non è premiata a priori**: sulle domande risolvibili è un errore, e un'astensione
  non ha contenuto, quindi non conta come risposta corretta nel primo livello.
- **Annotazione alla cieca**: il foglio `annotazione.csv` è prodotto con righe mescolate e senza
  il nome della configurazione; la corrispondenza è in `chiave_annotazione.csv`, da aprire solo
  a annotazione finita. Limite: alcuni testi di B hanno una forma riconoscibile (per esempio
  l'astensione standard "Non ho trovato nei regolamenti…"), quindi la cecità è parziale e va
  dichiarata nella tesi.
- **Il verdetto interno del controllo di B** (sufficient / insufficient / ambiguous) si usa solo
  nell'analisi degli errori, mai per assegnare il punteggio.

## 7. Analisi degli errori (terza sottodomanda)

Per ogni risposta non pienamente corretta si indica la causa principale:

- **recupero**: il passaggio necessario non è tra quelli recuperati (colonna
  `passaggio_gold_recuperato_rank` vuota);
- **decisione**: il passaggio c'era, ma il sistema ha scelto un comportamento non accettabile;
- **generazione**: il comportamento è adeguato ma il contenuto non supera il primo livello.

Il foglio contiene un *errore suggerito* calcolato in automatico, da confermare.

## 8. Uso pratico

```bash
# esecuzione: produce anche il foglio di annotazione alla cieca
python -m ragtesi --cfg configs/unipd_claude.yaml run --dataset data/datasets/unipd_v3.jsonl --repeats 3

# rigenerare il foglio (per esempio dopo aver corretto il dataset)
python -m ragtesi --cfg configs/unipd_claude.yaml annotate runs/<cartella> --dataset data/datasets/unipd_v3.jsonl

# metriche automatiche e, dopo l'annotazione, dei due livelli
python -m ragtesi --cfg configs/unipd_claude.yaml evaluate runs/<cartella> --dataset data/datasets/unipd_v3.jsonl \
    --annotations runs/<cartella>/annotazione.csv
```

Colonne da compilare in `annotazione.csv`: `L1_corretta`, `L1_completa`, `L1_supportata`
(0, 1 o NA), `L2_comportamento_osservato` (uno dei cinque comportamenti, in inglese come
nella colonna `comportamento_suggerito`; se si lascia vuota si usa il suggerimento), `tipo_errore`
e `note`.

Le metriche automatiche stimano il secondo livello dalla sola decisione della pipeline e dal
testo; sono utili per un primo sguardo, ma nella tesi vanno riportati i valori dell'annotazione
manuale. Conviene inoltre far annotare un campione (per esempio il 20%) a una seconda persona e
riportare l'accordo tra annotatori.
