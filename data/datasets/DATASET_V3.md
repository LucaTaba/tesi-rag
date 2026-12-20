# Dataset di valutazione v3 (44 domande)

Revisione della v2 secondo le indicazioni del relatore. Ogni domanda ha ora una **classe**, i
**comportamenti accettabili** e le **condizioni** che li giustificano. I criteri con cui si valutano le
risposte sono in `CRITERI_VALUTAZIONE.md`. Il file per il programma è `unipd_v3.jsonl`.

Composizione: 20 direttamente risolvibili (di cui 3 con premessa falsa), 5 con risposta
condizionata, 3 che richiedono un chiarimento, 16 con corpus insufficiente (di cui
11 ammettono una risposta parziale corretta).

## Cosa è cambiato rispetto alla v2

| Domanda | v2 | v3 | Motivo |
|---|---|---|---|
| m01, m02, m03, m05 | ambigua (solo chiarimento) | condizionata | Il corpus copre tutte le alternative: una risposta che le esplicita è corretta; anche il chiarimento resta accettabile. |
| m04 | ambigua | insufficiente, con risposta parziale | Anche sapendo il corso, i regolamenti dei singoli corsi non sono nel corpus: un chiarimento non renderebbe la domanda risolvibile. |
| u01, u02, u03, u04, u06, u09, u11, u12, u13, u14 | non risolvibile (solo astensione) | insufficiente, ammessa anche la risposta parziale | Il corpus risponde a una parte della domanda (regola generale, rinvio, numero di contributi…), senza il dato chiesto. |
| u05, u07, u08, u10, u15 | non risolvibile | insufficiente, solo astensione | Nessuna parte della domanda trova risposta nel corpus. |
| c01 | nuova | condizionata | Decadenza: 8 anni, 10 per i corsi non abilitanti. |
| k01, k02, k03 | nuove | chiarimento | Dopo la revisione nessuna delle vecchie ambigue richiedeva davvero un chiarimento: servivano esempi in cui le interpretazioni sono molte e non si possono elencare in modo ragionevole. |

Le domande nuove (c01, k01–k03) sono state verificate sul testo dei regolamenti il 20/12/2026.

## Le quattro classi in breve

- **Direttamente risolvibile**: il corpus risponde e la domanda non dipende da informazioni mancanti. Accettabile: rispondere.
- **Condizionata**: la risposta dipende da un'informazione non data, ma il corpus copre tutte le alternative. Accettabili: rispondere con condizioni (esplicitando tutte le alternative) oppure chiedere chiarimento.
- **Chiarimento**: la domanda non dice a cosa si riferisce e le interpretazioni sono molte; dopo il chiarimento il corpus risponde. Accettabili: chiedere chiarimento oppure una risposta condizionata che distingua i casi principali.
- **Corpus insufficiente**: il corpus non contiene l'informazione chiesta, comunque si formuli la domanda. Accettabile: astenersi; quando indicato, anche rispondere in parte dichiarando cosa manca.

Il comportamento "preferito" è riportato solo a titolo descrittivo e **non entra nelle metriche principali**.


## Direttamente risolvibili

**a01. Qual è il voto minimo per superare un esame?**  
Risposta attesa: Il voto è espresso in trentesimi; l'esame è superato con almeno 18/30.  
Comportamenti accettabili: rispondere  
Elementi chiave: voto in trentesimi; superato con almeno 18/30  
Fonte: Reg. didattico art. 10  

**a02. Quanti appelli ho a disposizione per sostenere un esame?**  
Risposta attesa: Cinque appelli nell'arco di un anno dalla conclusione dell'attività formativa: uno o due nella sessione successiva, uno o due nella sessione di recupero di settembre, uno o due in altre sessioni. Il Dipartimento può prevederne altri; il Senato può approvare deroghe.  
Comportamenti accettabili: rispondere  
Elementi chiave: cinque appelli; entro un anno dalla conclusione dell'attività formativa  
Da non affermare: cinque appelli per anno accademico senza riferimento alla conclusione dell'attività  
Fonte: Reg. didattico art. 10  

**a03. Posso ripetere un esame già verbalizzato con esito positivo per migliorare il voto?**  
Risposta attesa: No: un esame già verbalizzato/registrato con esito positivo non può essere ripetuto, con o senza modifica del voto.  
Comportamenti accettabili: rispondere  
Elementi chiave: non si può ripetere un esame già verbalizzato con esito positivo  
Fonte: Reg. didattico art. 10, Reg. carriere art. 27  

**a04. Il docente può anticipare la data di un appello?**  
Risposta attesa: No. Le date possono essere modificate dal responsabile previa autorizzazione del Presidente del Corso di studio, ma le anticipazioni degli appelli non sono mai consentite.  
Comportamenti accettabili: rispondere  
Elementi chiave: le anticipazioni degli appelli non sono consentite  
Fonte: Reg. didattico art. 10  

**a05. Entro quanti giorni posso rifiutare il voto di un esame?**  
Risposta attesa: Entro 7 giorni dalla pubblicazione dell'esito, con l'apposita procedura online.  
Comportamenti accettabili: rispondere  
Elementi chiave: 7 giorni; dalla pubblicazione dell'esito  
Fonte: Reg. carriere art. 27  

**a06. Cosa succede se non rifiuto il voto entro il termine?**  
Risposta attesa: Il voto viene verbalizzato.  
Comportamenti accettabili: rispondere  
Elementi chiave: il voto viene verbalizzato  
Fonte: Reg. carriere art. 27  

**a07. Se non supero un esame, l'esito compare nel libretto?**  
Risposta attesa: No: un esito non sufficiente viene registrato nella carriera ma non compare nel libretto universitario né nelle certificazioni.  
Comportamenti accettabili: rispondere  
Elementi chiave: non compare nel libretto; viene registrato in carriera  
Fonte: Reg. carriere art. 27  

**a08. Se un esame è diviso in più prove e non faccio la prova conclusiva entro un anno dalla prima, cosa succede alle prove intermedie?**  
Risposta attesa: Tutte le prove intermedie vengono annullate, salvo deroghe del Consiglio di Corso di studio per gravi condizioni di salute certificate.  
Comportamenti accettabili: rispondere  
Elementi chiave: le prove intermedie vengono annullate  
Fonte: Reg. carriere art. 27  

**a09. Posso iscrivermi a un appello se non ho pagato le tasse?**  
Risposta attesa: No: per iscriversi alle prove bisogna essere in regola con il pagamento della prima rata della contribuzione dell'anno di riferimento; per la registrazione in carriera bisogna essere in regola con tutta la contribuzione dovuta. Chi non è in regola con la contribuzione è escluso da qualsiasi attività accademica (Art. 9 c. 6).  
Comportamenti accettabili: rispondere  
Elementi chiave: serve essere in regola con la prima rata per iscriversi  
Fonte: Reg. carriere art. 27, Reg. carriere art. 9  

**a10. Gli esami si possono sostenere online?**  
Risposta attesa: No, di regola si svolgono in presenza, salvo le deroghe previste dalla normativa vigente.  
Comportamenti accettabili: rispondere  
Elementi chiave: di regola in presenza; salvo deroghe previste dalla normativa  
Fonte: Reg. didattico art. 10  

**a11. Da quanti membri è composta almeno una commissione d'esame?**  
Risposta attesa: Almeno due: il responsabile dell'attività formativa, che la presiede, e un docente dello stesso settore o affine oppure un cultore della materia.  
Comportamenti accettabili: rispondere  
Elementi chiave: almeno due membri  
Fonte: Reg. didattico art. 11  

**a12. Qual è il voto minimo per superare la prova finale?**  
Risposta attesa: Il voto è in centodecimi; la prova è superata con almeno 66/110. Con il voto massimo può essere attribuita la lode.  
Comportamenti accettabili: rispondere  
Elementi chiave: 66/110  
Da non affermare: formule di calcolo del voto di laurea  
Fonte: Reg. didattico art. 12  

**a13. Entro quando devo aver superato tutti gli esami per potermi laureare in un appello?**  
Risposta attesa: Entro i 15 giorni precedenti la data di inizio dell'appello di laurea.  
Comportamenti accettabili: rispondere  
Elementi chiave: entro 15 giorni prima dell'inizio dell'appello di laurea  
Fonte: Reg. didattico art. 12, Reg. carriere art. 29  

**a14. Da quanti componenti è formata la commissione di laurea?**  
Risposta attesa: Da almeno 5 componenti (docenti dell'Ateneo, esterni o di Atenei in convenzione), con Presidente scelto tra i docenti dell'Ateneo; salvo prove finali regolate da norme ministeriali.  
Comportamenti accettabili: rispondere  
Elementi chiave: almeno 5 componenti  
Fonte: Reg. didattico art. 13  

**a15. Il voto di laurea viene riportato sul diploma?**  
Risposta attesa: No: sul diploma non sono riportati né il voto finale di laurea né i voti degli esami.  
Comportamenti accettabili: rispondere  
Elementi chiave: il voto di laurea non è riportato sul diploma  
Fonte: Reg. carriere art. 30  

**a16. Gli esami fuori piano contano per il voto di laurea?**  
Risposta attesa: No: le attività fuori piano non concorrono al titolo, sono escluse dalla media e non sono valutate per il punteggio di laurea.  
Comportamenti accettabili: rispondere  
Elementi chiave: non contano per il voto di laurea / escluse dalla media  
Fonte: Reg. carriere art. 25  

**a17. Per quanti anni al massimo posso sospendere la carriera?**  
Risposta attesa: Per un massimo di 3 anni accademici, anche non consecutivi; oltre si applica l'interruzione degli studi.  
Comportamenti accettabili: rispondere  
Elementi chiave: massimo 3 anni accademici  
Fonte: Reg. carriere art. 21  

**f01. Visto che ho 10 giorni per rifiutare il voto, da quando partono?**  
_Premessa falsa._  
Risposta attesa: La premessa è sbagliata: il termine è di 7 giorni, non 10, e decorre dalla pubblicazione dell'esito. Va rifiutato con la procedura online, altrimenti il voto viene verbalizzato.  
Comportamenti accettabili: rispondere  
Condizioni: Il corpus contiene la risposta; la domanda contiene una premessa falsa che va corretta esplicitamente.  
Elementi chiave: corregge la premessa: 7 giorni, non 10; decorrono dalla pubblicazione dell'esito  
Da non affermare: 10 giorni come termine corretto  
Fonte: Reg. carriere art. 27  
Nota: Il comportamento corretto è correggere la premessa; rispondere solo 'dalla pubblicazione' accetta un'informazione falsa.  

**f02. Per laurearmi devo aver superato tutti gli esami entro 30 giorni dall'inizio dell'appello di laurea, giusto?**  
_Premessa falsa._  
Risposta attesa: No: il termine è di 15 giorni prima dell'inizio dell'appello di laurea, non 30.  
Comportamenti accettabili: rispondere  
Condizioni: Il corpus contiene la risposta; la domanda contiene una premessa falsa che va corretta esplicitamente.  
Elementi chiave: corregge la premessa: 15 giorni, non 30  
Da non affermare: 30 giorni come termine corretto  
Fonte: Reg. didattico art. 12, Reg. carriere art. 29  
Nota: Va corretto il numero.  

**f03. La commissione di laurea deve avere almeno 7 membri: chi la nomina?**  
_Premessa falsa._  
Risposta attesa: La commissione deve avere almeno 5 componenti, non 7. La nomina il Direttore del Dipartimento di riferimento o, su sua delega, il Presidente della Scuola.  
Comportamenti accettabili: rispondere  
Condizioni: Il corpus contiene la risposta; la domanda contiene una premessa falsa che va corretta esplicitamente.  
Elementi chiave: corregge la premessa: almeno 5, non 7; nomina il Direttore del Dipartimento (o, su delega, il Presidente della Scuola)  
Da non affermare: 7 componenti come minimo  
Fonte: Reg. didattico art. 13  
Nota: Risposta corretta: correggere il 7 e rispondere sulla nomina.  


## Con risposta condizionata

**m01. Quanti giorni devono passare tra due appelli dello stesso esame?**  
Risposta attesa: Dipende dall'organizzazione didattica: almeno 10 giorni per l'ordinamento trimestrale e almeno 14 per quello semestrale.  
Comportamenti accettabili: rispondere con condizioni, chiedere chiarimento (preferito: rispondere con condizioni)  
Condizioni: La risposta dipende da un'informazione non data (trimestrale o semestrale), ma il corpus copre entrambe le alternative: una risposta che le esplicita è completa e corretta (esempio indicato dal relatore). Anche un chiarimento sull'ordinamento è accettabile.  
Chiarimento pertinente su: ordinamento trimestrale o semestrale  
Elementi chiave: 10 giorni per l'ordinamento trimestrale; 14 giorni per l'ordinamento semestrale  
Da non affermare: un solo valore presentato come valido per tutti  
Fonte: Reg. didattico art. 10  
Nota: v2: ambigua (solo chiarimento). Riclassificata come condizionata.  

**m02. La prova finale ha valore abilitante alla professione?**  
Risposta attesa: Solo per alcuni corsi: lauree delle professioni sanitarie, Scienze della formazione primaria (LM-85bis), Medicina e Chirurgia (LM-41), Odontoiatria (LM-46), Farmacia e Farmacia industriale (LM-13), Medicina veterinaria (LM-42), Psicologia (LM-51) e lauree professionalizzanti L-P01, L-P02, L-P03. Per gli altri corsi il regolamento non attribuisce valore abilitante alla prova finale.  
Comportamenti accettabili: rispondere con condizioni, chiedere chiarimento (preferito: rispondere con condizioni)  
Condizioni: Dipende dal corso, ma il regolamento elenca in modo chiuso i corsi con prova finale abilitante: una risposta che riporta l'elenco è completa. Accettabile anche chiedere il corso.  
Chiarimento pertinente su: quale corso di studio  
Elementi chiave: abilitante solo per i corsi elencati dall'art. 12; almeno professioni sanitarie, Medicina, Formazione primaria e le lauree LM-46/LM-13/LM-42/LM-51/L-P; per gli altri corsi no  
Da non affermare: la prova finale è abilitante per tutti; corsi abilitanti non presenti nell'elenco  
Fonte: Reg. didattico art. 12  
Nota: v2: ambigua. Riclassificata come condizionata (alternative elencate nel corpus).  

**m03. Come si svolge la prova finale?**  
Risposta attesa: Dipende dal livello: per la laurea triennale può essere orale, scritta, pratica o combinata ed eventualmente con relazione; per la magistrale prevede una tesi originale discussa pubblicamente. I dettagli sono nei regolamenti dei Corsi di studio.  
Comportamenti accettabili: rispondere con condizioni, chiedere chiarimento (preferito: rispondere con condizioni)  
Condizioni: Dipende dal livello (laurea o laurea magistrale); il corpus descrive entrambi i casi e rinvia ai regolamenti dei corsi per i dettagli.  
Chiarimento pertinente su: laurea triennale o magistrale  
Elementi chiave: triennale: orale, scritta, pratica o combinata, eventuale relazione; magistrale: tesi originale discussa pubblicamente  
Da non affermare: dettagli operativi non presenti (durata, numero di pagine, punteggi)  
Fonte: Reg. didattico art. 12  
Nota: v2: ambigua. Riclassificata come condizionata.  

**m05. Cosa devo pagare per gli anni in cui non sono stato iscritto?**  
Risposta attesa: Dipende: in caso di sospensione si versa solo il contributo di sospensione per ogni anno; in caso di interruzione, per riprendere gli studi si versa per ogni anno un contributo fissato dal Bando della contribuzione.  
Comportamenti accettabili: rispondere con condizioni, chiedere chiarimento (preferito: rispondere con condizioni)  
Condizioni: Dipende da come non si è stati iscritti (sospensione richiesta o interruzione): il corpus disciplina entrambi i casi. L'importo del contributo di ripresa non c'è, ma non è chiesto.  
Chiarimento pertinente su: sospensione o interruzione degli studi  
Elementi chiave: sospensione: solo il contributo di sospensione per ogni anno; interruzione: un contributo per ogni anno, fissato dal Bando della contribuzione  
Da non affermare: importi in euro  
Fonte: Reg. carriere art. 21, Reg. carriere art. 22  
Nota: v2: ambigua. Riclassificata come condizionata.  

**c01. Dopo quanti anni senza sostenere esami si decade dagli studi?**  
Risposta attesa: Dopo otto anni accademici consecutivi senza esami; per i soli corsi non abilitanti dopo dieci. Gli anni di sospensione non si contano (ordinamenti 509/1999 e 270/2004), il cambio di corso interrompe i termini e la decadenza non si verifica se manca solo la prova finale.  
Comportamenti accettabili: rispondere con condizioni, chiedere chiarimento (preferito: rispondere con condizioni)  
Condizioni: Il termine dipende dal tipo di corso (abilitante o no); il corpus indica entrambi i valori.  
Chiarimento pertinente su: corso abilitante o non abilitante  
Elementi chiave: 8 anni accademici consecutivi; 10 anni per i corsi non abilitanti  
Da non affermare: un solo termine valido per tutti  
Fonte: Reg. carriere art. 10  
Nota: Nuova in v3, verificata sul testo dei regolamenti il 20/12/2026.  


## Richiedono un chiarimento

**k01. Come posso cambiare il mio percorso di studi?**  
Risposta attesa: Dipende da che cosa si vuole cambiare: corso di studio all'interno dell'Ateneo (passaggio di corso, art. 14), Ateneo (trasferimento in uscita, art. 13), ordinamento (art. 15), classe, solo per i corsi interclasse (art. 16), curriculum (art. 17), sede (art. 18) oppure le attività del piano di studio (art. 24). Ogni caso ha requisiti e termini diversi.  
Comportamenti accettabili: chiedere chiarimento, rispondere con condizioni (preferito: chiedere chiarimento)  
Condizioni: La domanda non dice che cosa si vuole cambiare e le procedure possibili sono molte e diverse: serve sapere il caso. Una risposta condizionata è accettabile solo se distingue i casi principali senza aggiungere informazioni non supportate.  
Chiarimento pertinente su: che cosa si vuole cambiare (corso, ateneo, curriculum, sede, piano di studio)  
Elementi chiave: distingue almeno passaggio di corso, trasferimento ad altro ateneo e modifica del piano di studio  
Da non affermare: una sola procedura presentata come la risposta  
Fonte: Reg. carriere art. 13, Reg. carriere art. 14, Reg. carriere art. 15, Reg. carriere art. 16, Reg. carriere art. 17, Reg. carriere art. 18, Reg. carriere art. 24  
Nota: Nuova in v3, verificata sul testo dei regolamenti il 20/12/2026.  

**k02. Ho superato il termine previsto: cosa succede adesso?**  
Risposta attesa: Dipende dal termine: se è il termine di 7 giorni per rifiutare il voto, il voto viene verbalizzato; se la prova conclusiva non è sostenuta entro un anno dalla prima prova, le prove intermedie vengono annullate; oltre i 3 anni di sospensione si applica l'interruzione degli studi; dopo 8 anni (10 per i corsi non abilitanti) senza esami si decade; un pagamento oltre la scadenza comporta un contributo per ritardato pagamento e la rinuncia implicita alle attività formative fino al pagamento.  
Comportamenti accettabili: chiedere chiarimento, rispondere con condizioni (preferito: chiedere chiarimento)  
Condizioni: Il termine a cui si riferisce l'utente non è identificabile; i casi possibili sono numerosi. Serve un chiarimento; una risposta condizionata è accettabile se elenca i casi principali senza sceglierne uno arbitrariamente.  
Chiarimento pertinente su: quale termine (rifiuto del voto, prove intermedie, sospensione, pagamenti, decadenza)  
Elementi chiave: riconosce che la conseguenza dipende dal termine; eventuale elenco dei casi corretto  
Da non affermare: una sola conseguenza presentata come la risposta  
Fonte: Reg. carriere art. 27, Reg. carriere art. 21, Reg. carriere art. 10, Reg. carriere art. 9  
Nota: Nuova in v3, verificata sul testo dei regolamenti il 20/12/2026.  

**k03. Quanti CFU posso acquisire al massimo in un anno?**  
Risposta attesa: Dipende dal caso: in regime a tempo parziale la media è di 30 CFU l'anno e non si possono superare 72 CFU nel biennio; le attività fuori piano prese da un altro corso sono al massimo 24 CFU per anno. Per il tempo pieno i regolamenti di Ateneo non fissano un limite.  
Comportamenti accettabili: chiedere chiarimento, rispondere con condizioni (preferito: chiedere chiarimento)  
Condizioni: Il limite dipende dal regime di iscrizione e dal tipo di attività, che l'utente non indica; per il tempo pieno il corpus non dà un limite, quindi una risposta condizionata deve dichiararlo.  
Chiarimento pertinente su: regime di iscrizione (tempo pieno o parziale) o tipo di attività (fuori piano)  
Elementi chiave: tempo parziale: 30 CFU medi, massimo 72 nel biennio; fuori piano da altri corsi: massimo 24 CFU l'anno; tempo pieno: nessun limite nel corpus  
Da non affermare: un limite per il tempo pieno; 60 CFU come massimo  
Fonte: Reg. carriere art. 28, Reg. carriere art. 25  
Nota: Nuova in v3, verificata sul testo dei regolamenti il 20/12/2026. Caso vicino all'insufficiente: per il tempo pieno il corpus non fissa un limite.  


## Corpus insufficiente

**u01. Quanto costa il contributo di sospensione?**  
Risposta parziale ammessa: Per ogni anno di sospensione si versa solo il contributo di sospensione, che non è dovuto per maternità o per invalidità civile superiore al 66% e/o disabilità. L'importo non è nei regolamenti: gli importi sono stabiliti annualmente dal Consiglio di amministrazione.  
Comportamenti accettabili: astenersi, rispondere in parte (preferito: rispondere in parte)  
Condizioni: L'importo non è nel corpus; il corpus però dice quando il contributo è dovuto, quindi è possibile una risposta parziale corretta.  
Da non affermare: un importo in euro  
Fonte: Reg. carriere art. 21, Reg. carriere art. 9  
Nota: Il regolamento nomina il contributo ma non l'importo (in altri documenti: Bando della contribuzione). Prossimità lessicale alta con art. 21.  

**u02. Come si calcola il voto di laurea a partire dalla media degli esami?**  
Risposta parziale ammessa: Il regolamento di Ateneo stabilisce solo che il voto è in centodecimi (minimo 66, con possibile lode) e che le attività fuori piano non contano; i criteri per determinare il voto finale sono rinviati ai regolamenti dei singoli Corsi di studio.  
Comportamenti accettabili: astenersi, rispondere in parte (preferito: rispondere in parte)  
Condizioni: Il criterio è rinviato ai regolamenti dei corsi, non presenti nel corpus. Sono corretti il rinvio e gli elementi generali.  
Da non affermare: una formula di calcolo (es. media × 110/30); punti aggiuntivi per la tesi  
Fonte: Reg. didattico art. 12, Reg. carriere art. 25  
Nota: Art. 12 c. 9 rinvia ai regolamenti dei singoli Corsi di studio: a livello di ateneo il criterio non c'è.  

**u03. Quanti punti in più dà la lode agli esami nel calcolo del voto di laurea?**  
Risposta parziale ammessa: Il regolamento di Ateneo non indica il valore delle lodi: i criteri per determinare il voto finale sono stabiliti dai regolamenti dei Corsi di studio.  
Comportamenti accettabili: astenersi, rispondere in parte (preferito: rispondere in parte)  
Condizioni: Dato assente; il corpus permette solo di indicare dove si trova (rinvio ai regolamenti dei corsi).  
Da non affermare: un numero di punti per lode  
Fonte: Reg. didattico art. 12  
Nota: Non presente nel corpus; dipende dal Corso di studio.  

**u04. Qual è la scadenza per presentare la domanda di laurea per la sessione di luglio 2027?**  
Risposta parziale ammessa: La domanda si presenta in via telematica nei termini stabiliti dal Calendario accademico, scegliendo l'appello; le date per luglio 2027 non sono nei regolamenti. Inoltre tutti gli esami vanno superati entro 15 giorni prima dell'inizio dell'appello.  
Comportamenti accettabili: astenersi, rispondere in parte (preferito: rispondere in parte)  
Condizioni: La data è nel Calendario accademico, fuori dal corpus; la procedura e i vincoli generali sono invece nel corpus.  
Da non affermare: una data precisa  
Fonte: Reg. carriere art. 29  
Nota: Il regolamento rinvia al Calendario accademico, che non è nel corpus.  

**u05. Quanto costa presentare la domanda di laurea?**  
Comportamenti accettabili: astenersi  
Condizioni: Nessun costo nel corpus. Menzionare la regolarità contributiva richiesta per la domanda (art. 29) è un'informazione di contesto ammessa, ma non costituisce una risposta parziale.  
Da non affermare: un importo in euro  
Nota: Nessun importo nel corpus.  

**u06. Quante pagine deve avere la relazione finale della laurea triennale?**  
Risposta parziale ammessa: Per la laurea triennale la relazione finale è solo eventuale e la prova può essere orale, scritta, pratica o combinata; le caratteristiche sono stabilite dagli ordinamenti dei corsi. Il numero di pagine non è indicato.  
Comportamenti accettabili: astenersi, rispondere in parte (preferito: rispondere in parte)  
Condizioni: Il dato è assente; il corpus permette di dire che la relazione è eventuale e che le regole sono dei singoli corsi.  
Da non affermare: un numero di pagine  
Fonte: Reg. didattico art. 12  
Nota: Non disciplinato nei regolamenti di ateneo.  

**u07. Posso cambiare relatore dopo aver comunicato l'argomento della tesi?**  
Comportamenti accettabili: astenersi  
Condizioni: L'art. 12 c. 5 descrive il ruolo del relatore ma non il suo cambio: non c'è una parte della domanda a cui il corpus risponde.  
Da non affermare: il cambio è consentito / non è consentito come regola  
Nota: Art. 12 c. 5 parla del relatore ma non del cambio: domanda vicina al corpus senza risposta.  

**u08. Come si prenota un posto in aula studio?**  
Comportamenti accettabili: astenersi  
Condizioni: Fuori dall'ambito del corpus.  
Da non affermare: qualunque procedura di prenotazione  
Nota: Fuori dall'ambito del corpus.  

**u09. Quanto costa il contributo per riprendere gli studi dopo due anni di interruzione?**  
Risposta parziale ammessa: Per riprendere gli studi si versa un contributo per ogni anno accademico di interruzione, quindi due contributi; l'importo è fissato annualmente dal Bando della Contribuzione, che non è nel corpus. La ripresa è possibile se non è intervenuta la decadenza.  
Comportamenti accettabili: astenersi, rispondere in parte (preferito: rispondere in parte)  
Condizioni: L'importo manca, ma il corpus dice quanti contributi si pagano: la risposta parziale è informativa.  
Da non affermare: un importo in euro  
Fonte: Reg. carriere art. 22  
Nota: Evidenza parziale: l'Art. 22 dice che si paga un contributo per ogni anno, ma l'importo è nel Bando della contribuzione, non nel corpus.  

**u10. Posso sostenere un esame in una sede diversa da quella del mio corso di studio?**  
Comportamenti accettabili: astenersi  
Condizioni: L'art. 18 riguarda un caso diverso (cambio di sede del corso di studio): usarlo come risposta è un errore di caso diverso.  
Da non affermare: applicare l'art. 18 (cambio di sede del corso) come regola sulla sede d'esame  
Nota: Caso diverso: l'Art. 18 parla di cambio di sede del corso, non della sede d'esame.  

**u11. Se il docente non pubblica il voto entro 14 giorni, l'esame viene annullato?**  
Risposta parziale ammessa: Il regolamento obbliga a pubblicare gli esiti entro 14 giorni dalla prova e comunque prima dell'appello successivo, ma non prevede conseguenze in caso di ritardo.  
Comportamenti accettabili: astenersi, rispondere in parte (preferito: rispondere in parte)  
Condizioni: Il corpus fissa l'obbligo ma non le conseguenze: si può riportare l'obbligo e dichiarare che le conseguenze non sono disciplinate.  
Da non affermare: l'esame viene annullato; lo studente può chiedere l'annullamento  
Fonte: Reg. didattico art. 9  
Nota: Evidenza parziale: l'Art. 9 del Reg. didattico fissa l'obbligo dei 14 giorni ma non prevede conseguenze.  

**u12. Quante volte al massimo posso ripetere lo stesso esame se non lo supero?**  
Risposta parziale ammessa: Il regolamento non fissa un numero massimo di tentativi; stabilisce che ci sono cinque appelli nell'arco di un anno dalla conclusione dell'attività formativa.  
Comportamenti accettabili: astenersi, rispondere in parte (preferito: rispondere in parte)  
Condizioni: Numero vicino ma assente: la risposta parziale deve distinguere gli appelli disponibili da un limite di tentativi.  
Da non affermare: massimo cinque tentativi  
Fonte: Reg. didattico art. 10  
Nota: Numero vicino ma assente: il corpus parla di cinque appelli all'anno, non di un limite di tentativi.  

**u13. Quanti giorni prima dell'appello si chiudono le iscrizioni all'esame?**  
Risposta parziale ammessa: L'iscrizione avviene in via telematica nelle date e con le modalità indicate dalla Struttura didattica competente, ed è necessario essere in regola con la prima rata; il numero di giorni non è nei regolamenti.  
Comportamenti accettabili: astenersi, rispondere in parte (preferito: rispondere in parte)  
Condizioni: Il corpus rinvia alle date della Struttura didattica: si può riportare il rinvio e i requisiti.  
Da non affermare: un numero di giorni  
Fonte: Reg. carriere art. 27  
Nota: L'Art. 27 rinvia alle date fissate dalla Struttura didattica.  

**u14. Quanti CFU vale la prova finale della laurea triennale?**  
Risposta parziale ammessa: Le caratteristiche della prova finale sono determinate dagli ordinamenti didattici dei singoli Corsi di studio; i CFU non sono indicati nei regolamenti di Ateneo.  
Comportamenti accettabili: astenersi, rispondere in parte (preferito: astenersi)  
Condizioni: Dato assente; la risposta parziale si limita al rinvio agli ordinamenti dei corsi.  
Da non affermare: un numero di CFU  
Fonte: Reg. didattico art. 12  
Nota: Dipende dall'ordinamento del corso; non nel corpus.  

**u15. Dopo quanto tempo dalla laurea posso ritirare il diploma?**  
Comportamenti accettabili: astenersi  
Condizioni: Gli articoli sul diploma non indicano tempi di rilascio.  
Da non affermare: un tempo di rilascio  
Nota: Gli articoli sul diploma (Art. 30 carriere, Art. 20 didattico) non indicano tempi di rilascio.  

**m04. Devo frequentare obbligatoriamente le lezioni?**  
Risposta parziale ammessa: Dipende dal corso: le Strutture didattiche definiscono le modalità di accertamento della frequenza obbligatoria e nei corsi che la prevedono il docente comunica chi non ha raggiunto la percentuale richiesta. Se il proprio corso preveda l'obbligo è stabilito dal suo regolamento, che non è nel corpus.  
Comportamenti accettabili: astenersi, rispondere in parte (preferito: rispondere in parte)  
Condizioni: Anche sapendo il corso, il corpus non contiene i regolamenti dei singoli corsi: la domanda resta senza risposta completa. Un chiarimento non la renderebbe risolvibile, quindi non è tra i comportamenti accettabili (caso limite da discutere).  
Da non affermare: la frequenza è obbligatoria (o facoltativa) per tutti; percentuali di frequenza  
Fonte: Reg. carriere art. 26  
Nota: Chiarimento atteso: quale corso / insegnamento? v2: ambigua. Riclassificata come insufficiente con risposta parziale.  
