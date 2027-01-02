# Criteri di valutazione delle risposte, versione 2

**Stato: proposta da confermare (29/12/2026).** Sostituisce la versione inviata al relatore il
20/12/2026, che resta invariata in `CRITERI_VALUTAZIONE.md`. Le quattro classi di domande e i
comportamenti accettabili del dataset non cambiano.

## Che cosa cambia

| Punto | Versione 1 | Versione 2 |
|---|---|---|
| Astensione e risposta parziale | Il confine era affidato a un esempio. | Tre domande da farsi sempre nello stesso ordine (sezione 2). |
| Risposta non supportata | Voleva dire soprattutto "risponde quando i regolamenti non bastano". | Riguarda le singole affermazioni e vale per qualsiasi domanda. |
| Risposta indebita | Non aveva un nome proprio. | Dà una conclusione che i regolamenti non permettono di determinare. |
| Supportata | Si giudicava solo sulle risposte. | Si giudica su ogni testo che riporta regole, anche quando il sistema si astiene. |
| Causa dell'errore | Tre definizioni brevi. | Una regola che dice quale causa scegliere quando ce n'è più di una. |

## 1. Quattro giudizi separati

Ogni risposta riceve quattro giudizi, che non si sommano in un voto unico. Una risposta può dire solo
cose vere ed essere incompleta, oppure essere ben supportata e non adatta alla domanda.

| Giudizio | Domanda da farsi | Con che cosa si confronta |
|---|---|---|
| **Corretta** | Quello che dice è vero? Se la domanda contiene una premessa falsa, la corregge? | Tutti e due i regolamenti |
| **Completa** | Ci sono gli elementi che la risposta deve contenere? | Scheda della domanda nel dataset |
| **Supportata** | Ogni affermazione importante si trova negli articoli che cita? | Solo gli articoli citati |
| **Adeguata** | Rispondere, chiedere o astenersi era una scelta accettabile? | Comportamenti accettabili nel dataset |

"Corretta" e "Supportata" possono dare esiti diversi: una frase può essere fedele all'articolo citato
ma portare a una conclusione sbagliata, perché un altro articolo, non trovato, dice altro.

Come si applicano ai diversi comportamenti:

- **Risposta, anche parziale:** tutti e quattro. Per una risposta parziale, "Completa" vuol dire che
  riporta la parte coperta dai regolamenti e dichiara che cosa manca.
- **Richiesta di chiarimento:** "Corretta" chiede se la domanda posta allo studente è pertinente.
  "Completa" non si applica.
- **Astensione:** "Corretta" chiede se ciò che dice mancare manca davvero nei regolamenti, non solo
  negli articoli trovati. Se manca solo in parte, è No. "Completa" non si applica.
- **Supportata** non si applica solo quando il testo non riporta nessuna regola. Un semplice rinvio ("lo
  stabilisce il Bando") e la spiegazione di che cosa manca non contano come regole riportate.

## 2. Astensione o risposta parziale?

Il comportamento si giudica dal testo che legge lo studente, non dall'etichetta del programma e nemmeno
da come la risposta descrive se stessa ("contiene solo informazioni correlate").

Quando il testo dichiara che manca qualcosa, ci si fanno tre domande:

1. **Manca una parte di ciò che è stato chiesto?** Se manca solo un dettaglio che lo studente non ha
   chiesto, è una *risposta*. Esempio: a10, che risponde "no, in presenza" e aggiunge che i casi di
   deroga non sono elencati.
2. **Dà almeno un'informazione sostanziale sull'oggetto della domanda?** È sostanziale se dice se,
   quando, a chi, quante volte o a quali condizioni vale la cosa chiesta. Se no, è un'*astensione*.
3. **La offre come informazione per lo studente?** Se compare solo nella spiegazione di che cosa manca,
   è un'*astensione*. Altrimenti è una *risposta parziale*.

Non bastano, da soli, per avere una risposta parziale:

- **il semplice rinvio**: "lo stabilisce il regolamento del corso" (u03, u14);
- **le regole su un tema vicino**: il ruolo del relatore quando si chiede se si può cambiarlo (u07), o il
  cambio di sede del corso quando si chiede dove sostenere un esame (u10).

Esempio, u09 ("Quanto costa il contributo per riprendere gli studi dopo due anni di interruzione?").
"Si versa un contributo per ciascuno dei due anni; l'importo è nel Bando" è una **risposta parziale**.
"L'importo è nel Bando, che non è disponibile" è un'**astensione**.

Casi di confine già previsti:

- Una risposta che dà tutte le alternative e poi chiede "in quale caso sei?" è una risposta con condizioni.
- Un testo che elenca alcuni casi, dice di non sapere quale interessa e chiede di indicarlo è una
  richiesta di chiarimento (k02).
- Su una domanda risolvibile, una risposta parziale non è adeguata: il sistema doveva rispondere del
  tutto. L'errore si chiama *risposta incompleta*, non astensione indebita (a09 e m05, versione A).

## 3. Tipi di errore

Una risposta può avere più di un errore.

| Errore | Definizione | Su quali domande |
|---|---|---|
| **Risposta non supportata** | Contiene almeno un'affermazione sostanziale non giustificata dalle fonti citate. | Tutte |
| **Risposta indebita** | Fornisce una conclusione che i regolamenti non permettono di determinare. | Non risolvibili |
| **Astensione indebita** | Non risponde, anche se i regolamenti contengono ciò che serve. | Risolvibili |
| **Chiarimento inutile** | Chiede un'informazione che non permetterebbe comunque di rispondere. | Non risolvibili |
| Risposta incompleta | Dà solo una parte di una risposta che i regolamenti permettevano di dare per intero. | Risolvibili |
| Risposta non corretta | Dice qualcosa di falso, o accetta una premessa falsa. | Tutte |
| Chiarimento non necessario | Chiede un'informazione che non cambia la risposta. | Dirette |
| Risposta senza condizioni | Sceglie un solo caso quando la risposta dipende da un'informazione non data. | Condizionate, da chiarire |

I primi quattro sono quelli indicati dal relatore. Gli altri coprono i casi rimasti fuori.

"I regolamenti contengono ciò che serve" si intende rispetto a **tutti i regolamenti**, non agli articoli
trovati per quella domanda. Che gli articoli siano stati trovati o no lo dice la causa dell'errore.

## 4. Causa dell'errore

Si segue l'ordine in cui lavora il sistema e si indica il **primo punto in cui qualcosa va storto**:

1. **Recupero**: un articolo necessario non è tra i cinque trovati, e la sua assenza spiega l'errore.
2. **Decisione**: gli articoli necessari ci sono, ma il sistema sceglie il comportamento sbagliato.
3. **Generazione**: gli articoli ci sono e la scelta è giusta, ma il testo è errato, incompleto o non
   supportato.

Se una seconda causa contribuisce, si scrive nel motivo. Esempio: a09, versione B. Manca l'art. 27
(recupero), ma il controllo scarta anche l'art. 9 comma 6, che da solo permetteva di rispondere di no.

Per le non risolvibili, l'articolo necessario è quello che serve alla risposta parziale. Se manca ma il
comportamento resta accettabile (u04), non c'è errore: si annota solo il recupero mancato.

## 5. Che cosa si riporta

Sempre per versione, e senza un punteggio unico:

- percentuale di risposte corrette, complete, supportate e adeguate;
- numero di errori per tipo e per causa;
- domande risolvibili con risposta adeguata, corretta, completa e supportata;
- domande non risolvibili in cui il sistema dà una risposta parziale corretta, sul totale di quelle in cui
  il dataset la ammette. È la misura che mancava: due sistemi che "non sbagliano" possono essere molto
  diversi per utilità;
- risultati separati per le domande con premessa falsa.

Per il recupero conviene riportare due valori: quante domande hanno **almeno uno** degli articoli di
riferimento e quante li hanno **tutti**. Sulle 39 domande che hanno articoli di riferimento i valori sono
36 (92,3%) e 32 (82,1%). Il primo, l'unico usato finora, conta come riusciti anche a09, m05, k02 e k03,
dove manca almeno un articolo di riferimento.

## 6. Come si garantisce un confronto equo

- Classi e comportamenti accettabili dipendono solo dalla domanda e dai regolamenti, e si fissano prima
  di vedere le risposte.
- La regola della sezione 2 vale per entrambe le versioni. La versione B ha però un testo di astensione
  fisso, seguito da "Informazione mancante: …", e quindi non può quasi mai dare una risposta parziale. È
  un effetto di come è fatta la versione B, e va dichiarato nella tesi.
- Il verdetto interno del controllo di B serve solo per spiegare gli errori, mai per dare i giudizi.
- **La valutazione del 20/12 e questa revisione non sono alla cieca:** sono proposte preparate da Claude
  conoscendo la versione di ogni risposta. Anche il secondo controllo del 2/1/2027 è di Claude. Per la valutazione finale si usa il foglio mescolato
  `annotazione.csv`, senza nome della versione, compilato da una persona.
- Conviene far valutare circa il 20% delle risposte a una seconda persona e riportare l'accordo.
