# Confronto A/B sul dataset v3 (prima lettura)

Esecuzione `runs/20261220-194400`: 44 domande del dataset v3, una ripetizione, Claude Sonnet 5.5
(effort medium), recupero solo BM25, top 5, articolo intero. File in questa cartella:
`20261220-194400/` (risposte, metriche automatiche, foglio di annotazione alla cieca).

**Attenzione:** i numeri sul comportamento sono una prima lettura, fatta leggendo le risposte e con
la stima automatica dal testo. Il primo livello (corretta, completa, supportata) non è ancora
annotato. I valori definitivi vengono dall'annotazione di `annotazione.csv`.

## Metriche automatiche

| | Baseline (A) | Controllo evidenze (B) |
|---|---|---|
| Recall@5 del recupero / MRR | 92,3% / 0,77 | uguale (stesso recupero) |
| Decisione della pipeline tra quelle accettabili | 90,9% | 90,9% |
| Comportamento accettabile, stima dal testo | 84,1% | 88,6% |
| Risposte su domande con corpus insufficiente | 1 su 16 (m04) | 0 su 16 |
| Astensioni su domande risolvibili (28) | 4 (m05, k01, k02, k03) | 3 (a09, f01, k03) |
| Risposte con citazione / citazione di un passaggio gold | 96,0% / 95,8% | 88,9% / 100% |
| Latenza media | 3,0 s | 3,8 s |
| Token di input / output | 265k / 13k | 416k / 14k (+57% input) |

## Prima lettura per classe

| Classe | Baseline (A) | Controllo evidenze (B) |
|---|---|---|
| Dirette (20) | 20 risposte; a09 è prudente ma corretta | 18 risposte; **si astiene su a09 e su f01** |
| Condizionate (5) | 4 risposte con le alternative; si astiene su m05 | 5 chiarimenti |
| Chiarimento (3) | 3 astensioni (k02 elenca però alcuni casi e chiede quale) | 2 chiarimenti; si astiene su k03 |
| Insufficienti (16) | 15 astensioni, quasi sempre con la parte coperta dal corpus; m04: risposta parziale (art. 36) | 15 astensioni; m04: chiarimento |

## Cosa emerge

1. **Nessuna delle due dà risposte non supportate sulle domande insufficienti.** L'effetto soffitto
   del primo esperimento resta: l'istruzione "non inventare" della baseline basta già. Il
   risultato va confermato con il primo livello dell'annotazione (affermazioni non supportate
   anche dentro risposte accettabili).
2. **Sulle condizionate le due configurazioni ora risultano equivalenti.** A elenca le alternative
   e B chiede chiarimento: con i nuovi criteri sono comportamenti entrambi corretti. Con i criteri
   della v2 la baseline sarebbe risultata in errore su tutte e quattro.
3. **Il costo del controllo si vede sulle dirette.** B si astiene su a09 (tasse e iscrizione agli
   appelli: giudica la norma non abbastanza esplicita) e su **f01** (premessa falsa): poiché i
   passaggi dicono 7 giorni e non 10, il controllo giudica le evidenze "insufficienti" invece di
   correggere la premessa. È un tipo di errore interessante per l'analisi.
4. **Sulle domande da chiarimento la baseline si astiene.** Non ha un modo esplicito per chiedere,
   e quando i casi sono molti dichiara di non poter rispondere. B chiede chiarimento in 2 casi su 3.
5. **Le astensioni della baseline sulle insufficienti sono in realtà ricche:** quasi sempre riporta
   la parte coperta dal corpus. In sede di annotazione molte potrebbero essere classificate come
   risposte parziali (comunque accettabili). B usa invece un'astensione standard con
   l'informazione mancante.
6. **Recupero.** m05 nella baseline fallisce perché l'art. 22 (interruzione) non viene recuperato;
   k01 e m04 non hanno il passaggio gold tra i primi 5.

## Prossimi passi

1. Annotare `annotazione.csv` alla cieca (primo livello e comportamento osservato).
2. Ripetere l'esecuzione 3 volte e, se possibile, con lo stesso modello per entrambe le prove
   precedenti (il primo confronto usava Opus 5.5).
3. Aggiungere domande con premessa falsa: f01 suggerisce che sono il punto debole del controllo.
