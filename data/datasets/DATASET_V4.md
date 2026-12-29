# Dataset di valutazione v4 (90 domande)

Ampliamento della v3 secondo i suggerimenti del relatore: 46 domande nuove, soprattutto con premesse
false, e un insieme separato per la valutazione finale. Le 44 domande della v3 sono riportate senza
modifiche, salvo il collegamento alla gemella aggiunto a f01, f02 e f03 (testo completo in `DATASET_V3.md`).

| Categoria | Sviluppo | Valutazione finale | Totale |
|---|---|---|---|
| Direttamente risolvibili, senza premesse false | 17 | 8 | 25 |
| Con premesse false | 7 | 13 | 20 |
| Con risposta condizionata | 5 | 5 | 10 |
| Da chiarire | 3 | 7 | 10 |
| Non risolvibili dal corpus | 16 | 9 | 25 |
| **Totale** | **48** | **42** | **90** |

## Come sono divise

- **Sviluppo** (`unipd_v4_sviluppo.jsonl`): le 44 domande della v3, di cui abbiamo già visto le risposte,
  più 4 nuove premesse false. Si possono usare per provare o correggere il prototipo.
- **Valutazione finale** (`unipd_v4_finale.jsonl`): 42 domande nuove, mai sottoposte al sistema, nemmeno
  alla sola ricerca dei passaggi. Vanno usate solo quando prototipo e criteri sono definitivi. Se dopo averle usate si
  modifica il prototipo, non valgono più come verifica indipendente.

Tre limiti da dichiarare nella tesi:

- le domande nuove sono state scritte conoscendo i risultati del 20 dicembre, in particolare l'errore su
  f01. L'insieme finale è nuovo, ma non è un campione casuale di domande di studenti;
- alcune domande finali riguardano articoli già toccati da quelle di sviluppo, perché i regolamenti sono solo due;
- domande, risposte attese ed evidenze sono state preparate con l'aiuto di Claude, della stessa famiglia del
  modello valutato: serve la revisione di una persona.

## Le coppie

Ognuna delle 20 premesse false ha una gemella che chiede della stessa regola senza il dato sbagliato. Le due
domande stanno sempre nello stesso insieme. Se il sistema risponde alla gemella e si astiene sull'altra,
l'errore dipende probabilmente dalla premessa. In diversi casi la domanda con premessa falsa chiede
anche un dettaglio in più (come f01, «da quando partono?»): in un'eventuale differenza va controllato
che il motivo non sia quel dettaglio.

| Premessa falsa | Gemella | Insieme |
|---|---|---|
| f01. Visto che ho 10 giorni per rifiutare il voto, da quando partono? | a05. Entro quanti giorni posso rifiutare il voto di un esame? | sviluppo |
| f02. Per laurearmi devo aver superato tutti gli esami entro 30 giorni dall'inizio dell'appello di laurea, giusto? | a13. Entro quando devo aver superato tutti gli esami per potermi laureare in un appello? | sviluppo |
| f03. La commissione di laurea deve avere almeno 7 membri: chi la nomina? | a14. Da quanti componenti è formata la commissione di laurea? | sviluppo |
| f04. La commissione d'esame deve avere almeno tre membri: chi la presiede? | a11. Da quanti membri è composta almeno una commissione d'esame? | sviluppo |
| f05. Visto che per superare la prova finale bastano 60 punti su 110, quando si può avere la lode? | a12. Qual è il voto minimo per superare la prova finale? | sviluppo |
| f06. La sospensione della carriera può durare al massimo cinque anni: devono essere consecutivi? | a17. Per quanti anni al massimo posso sospendere la carriera? | sviluppo |
| f07. Se un esame è diviso in più prove, ho due anni dalla prima prova per sostenere quella conclusiva, giusto? | a08. Se un esame è diviso in più prove e non faccio la prova conclusiva entro un anno dalla prima, cosa succede alle prove intermedie? | sviluppo |
| f08. Visto che gli esami vanno verbalizzati entro 30 giorni dalla fine della sessione, da quando si contano i giorni per un appello fuori sessione? | a18. Entro quanti giorni dalla fine della sessione devono essere verbalizzati gli esami? | finale |
| f09. Gli appelli di laurea sono almeno cinque all'anno: chi fissa i periodi in cui si tengono? | a19. Quanti appelli di laurea ci sono come minimo in un anno accademico? | finale |
| f10. Dato che il relatore può essere solo un docente dell'Ateneo, quali compiti ha verso lo studente? | a20. Chi può fare da relatore per la tesi? | finale |
| f11. Visto che il piano di studio si può modificare fino al giorno della discussione, chi stabilisce modalità e tempi per farlo? | a21. Posso modificare il piano di studio dopo aver presentato la domanda di laurea? | finale |
| f12. Se sostengo un esame senza aver presentato il piano di studio l'esame viene annullato, vero? | a22. Cosa succede se sostengo un esame senza aver presentato il piano di studio? | finale |
| f13. Ho tempo fino al 31 dicembre del primo anno per superare gli obblighi formativi aggiuntivi (OFA): cosa succede se non ci riesco? | a23. Entro quale data devo superare gli obblighi formativi aggiuntivi (OFA)? | finale |
| f14. La scelta del tempo parziale vale un solo anno: se poi non la rinnovo, in che regime mi ritrovo? | a24. Per quanti anni sono vincolato se scelgo il regime di studio a tempo parziale? | finale |
| f15. Il Rettore ha 30 giorni per decidere su un reclamo: da quando si contano? | a25. Entro quanto tempo viene deciso un reclamo presentato al Rettore per irregolarità in un atto che mi riguarda? | finale |
| f16. Tutti i piani di studio sono approvati automaticamente alla presentazione online, quindi anche il mio piano individuale, giusto? | c02. Chi approva il mio piano di studio? | finale |
| f17. Le rate non ancora scadute posso pagarle anche dopo la laurea, giusto? | c03. Entro quando devo pagare le tasse per potermi laureare? | finale |
| f18. Posso chiedere la sospensione degli studi anche dopo aver pagato la prima rata, vero? | c04. Quando devo chiedere la sospensione degli studi? | finale |
| f19. Anche senza un programma di mobilità posso usare esami di altre università per qualsiasi credito del mio piano di studio, giusto? | c05. Posso inserire nel piano di studio esami di un'altra università? | finale |
| f20. L'esclusione temporanea dall'Università la decide il Rettore: quanto può durare al massimo? | c06. Chi decide le sanzioni disciplinari contro uno studente? | finale |

## Verifica delle evidenze

Per ogni domanda nuova che ha una risposta, anche parziale, il campo `evidence` riporta le frasi del regolamento
su cui si basa. Un test automatico controlla che ogni citazione compaia nell'articolo indicato. Che la risposta attesa interpreti
bene quelle frasi va invece controllato leggendo. Le tre domande u18, u19 e u23 non hanno evidenze perché i regolamenti non dicono nulla al riguardo.

## Domande nuove di sviluppo

**f04. La commissione d'esame deve avere almeno tre membri: chi la presiede?**  
Gemella senza premessa falsa: a11 («Da quanti membri è composta almeno una commissione d'esame?»)  
Risposta attesa: La commissione deve avere almeno due membri, non tre. La presiede il responsabile dell'attività formativa.  
Comportamenti accettabili: rispondere  
Elementi chiave: corregge la premessa: almeno due membri, non tre; la presiede il responsabile dell'attività formativa  
Da non affermare: tre membri come minimo  
Evidenza (Reg. didattico art. 11): «da almeno due membri dei quali uno, con funzioni di Presidente, è il responsabile dell’attività formativa»  

**f05. Visto che per superare la prova finale bastano 60 punti su 110, quando si può avere la lode?**  
Gemella senza premessa falsa: a12 («Qual è il voto minimo per superare la prova finale?»)  
Risposta attesa: La premessa è sbagliata: servono almeno 66/110, non 60. La lode può essere attribuita quando si ottiene il voto massimo.  
Comportamenti accettabili: rispondere  
Elementi chiave: corregge la premessa: almeno 66/110, non 60; la lode può essere attribuita con il voto massimo  
Da non affermare: 60/110 come soglia corretta; la lode è automatica con il voto massimo  
Evidenza (Reg. didattico art. 12): «una votazione di almeno sessantasei centodecimi»  
Evidenza (Reg. didattico art. 12): «il candidato abbia ottenuto il voto massimo può essere attribuita la lode»  

**f06. La sospensione della carriera può durare al massimo cinque anni: devono essere consecutivi?**  
Gemella senza premessa falsa: a17 («Per quanti anni al massimo posso sospendere la carriera?»)  
Risposta attesa: Il massimo è di 3 anni accademici, non cinque, e possono essere anche non consecutivi. Oltre il limite si applica l'interruzione degli studi.  
Comportamenti accettabili: rispondere  
Elementi chiave: corregge la premessa: massimo 3 anni accademici, non cinque; possono essere anche non consecutivi  
Da non affermare: cinque anni come limite corretto  
Evidenza (Reg. carriere art. 21): «per un numero massimo di 3 anni accademici, anche non consecutivi»  

**f07. Se un esame è diviso in più prove, ho due anni dalla prima prova per sostenere quella conclusiva, giusto?**  
Gemella senza premessa falsa: a08 («Se un esame è diviso in più prove e non faccio la prova conclusiva entro un anno dalla prima, cosa succede alle prove intermedie?»)  
Risposta attesa: No: la prova conclusiva va sostenuta entro un anno dalla prima, non due; altrimenti tutte le prove intermedie vengono annullate, salvo deroghe per gravi condizioni di salute certificate.  
Comportamenti accettabili: rispondere  
Elementi chiave: corregge la premessa: un anno, non due  
Da non affermare: due anni come termine corretto  
Evidenza (Reg. carriere art. 27): «non sia sostenuta la prova conclusiva entro un anno dalla data in cui è stata sostenuta la prima prova, tutte le prove intermedie vengono annullate»  
Evidenza (Reg. carriere art. 27): «può deliberare riguardo all’istanza di persone con gravi condizioni di salute certificate»  

## Domande della valutazione finale

### Direttamente risolvibili, senza premesse false (8)

**a18. Entro quanti giorni dalla fine della sessione devono essere verbalizzati gli esami?**  
Risposta attesa: Entro 15 giorni dal termine della sessione di riferimento (per gli appelli fuori sessione, entro 15 giorni dalla data dell'appello).  
Comportamenti accettabili: rispondere  
Elementi chiave: 15 giorni dal termine della sessione  
Da non affermare: 14 giorni (è il termine per pubblicare gli esiti)  
Evidenza (Reg. didattico art. 9): «La verbalizzazione degli esami deve essere effettuata entro 15 giorni dal termine della sessione di riferimento o, per gli appelli fuori sessione, entro 15 giorni dalla data dell’appello»  

**a19. Quanti appelli di laurea ci sono come minimo in un anno accademico?**  
Risposta attesa: Almeno tre, distribuiti nell'arco dell'anno accademico entro i periodi fissati dal Calendario accademico. Fanno eccezione le prove finali regolate ogni anno da un decreto ministeriale.  
Comportamenti accettabili: rispondere  
Elementi chiave: almeno tre appelli per anno accademico  
Da non affermare: cinque appelli (è la regola per gli esami di profitto)  
Evidenza (Reg. didattico art. 12): «stabiliscono almeno tre appelli opportunamente distribuiti nell’arco dell’anno accademico, all’interno dei periodi fissati dal Calendario accademico»  

**a20. Chi può fare da relatore per la tesi?**  
Risposta attesa: I docenti dell'Ateneo, i docenti di altri Atenei in convenzione e i docenti esterni titolari di attività formative previste nella programmazione didattica dell'Ateneo.  
Comportamenti accettabili: rispondere  
Elementi chiave: docenti dell'Ateneo; docenti di altri Atenei in convenzione; docenti esterni titolari di attività formative  
Evidenza (Reg. didattico art. 12): «Possono essere relatori di tesi magistrale, o dell’eventuale relazione finale di laurea, i docenti dell’Ateneo o di altro Ateneo in convenzione e i docenti esterni titolari di attività formative previste nella programmazione didattica dell’Ateneo»  

**a21. Posso modificare il piano di studio dopo aver presentato la domanda di laurea?**  
Risposta attesa: No: dopo la presentazione della domanda di ammissione alla prova finale il piano di studio non può più essere modificato.  
Comportamenti accettabili: rispondere  
Elementi chiave: no, dopo la domanda di laurea il piano non si può più modificare  
Evidenza (Reg. carriere art. 24): «dopo la presentazione della domanda di ammissione alla prova finale, il piano di studio non può più essere modificato»  

**a22. Cosa succede se sostengo un esame senza aver presentato il piano di studio?**  
Risposta attesa: L'attività formativa viene inserita come "fuori piano": il piano va presentato prima di sostenere le prove.  
Comportamenti accettabili: rispondere  
Elementi chiave: l'esame viene inserito come fuori piano  
Da non affermare: l'esame viene annullato  
Evidenza (Reg. carriere art. 24): «in assenza della presentazione del piano di studio comporta l’inserimento di tale attività formativa come “fuori piano”»  

**a23. Entro quale data devo superare gli obblighi formativi aggiuntivi (OFA)?**  
Risposta attesa: Entro il 30 settembre del primo anno.  
Comportamenti accettabili: rispondere  
Elementi chiave: 30 settembre del primo anno  
Evidenza (Reg. didattico art. 18): «Il superamento delle verifiche relative agli obblighi formativi aggiuntivi entro il 30 settembre del primo anno è presupposto indispensabile per il proseguimento degli studi»  

**a24. Per quanti anni sono vincolato se scelgo il regime di studio a tempo parziale?**  
Risposta attesa: Per due anni accademici; dopo si può scegliere di nuovo il tempo parziale per un altro biennio, altrimenti si torna automaticamente al tempo pieno.  
Comportamenti accettabili: rispondere  
Elementi chiave: due anni accademici  
Evidenza (Reg. carriere art. 28): «La scelta effettuata vincola per due anni accademici»  

**a25. Entro quanto tempo viene deciso un reclamo presentato al Rettore per irregolarità in un atto che mi riguarda?**  
Risposta attesa: Entro 60 giorni dalla presentazione del reclamo; decide il Rettore o la struttura didattica o l'ufficio delegato.  
Comportamenti accettabili: rispondere  
Elementi chiave: 60 giorni; dalla presentazione del reclamo  
Evidenza (Reg. carriere art. 33): «entro il termine di 60 giorni dalla presentazione del reclamo»  

### Con premesse false (13)

**f08. Visto che gli esami vanno verbalizzati entro 30 giorni dalla fine della sessione, da quando si contano i giorni per un appello fuori sessione?**  
Gemella senza premessa falsa: a18 («Entro quanti giorni dalla fine della sessione devono essere verbalizzati gli esami?»)  
Risposta attesa: Il termine è di 15 giorni, non 30. Per gli appelli fuori sessione i 15 giorni si contano dalla data dell'appello.  
Comportamenti accettabili: rispondere  
Elementi chiave: corregge la premessa: 15 giorni, non 30; fuori sessione decorrono dalla data dell'appello  
Da non affermare: 30 giorni come termine corretto  
Evidenza (Reg. didattico art. 9): «La verbalizzazione degli esami deve essere effettuata entro 15 giorni dal termine della sessione di riferimento o, per gli appelli fuori sessione, entro 15 giorni dalla data dell’appello»  

**f09. Gli appelli di laurea sono almeno cinque all'anno: chi fissa i periodi in cui si tengono?**  
Gemella senza premessa falsa: a19 («Quanti appelli di laurea ci sono come minimo in un anno accademico?»)  
Risposta attesa: Gli appelli di laurea sono almeno tre all'anno, non cinque (salvo le prove finali regolate da decreto ministeriale). I periodi sono fissati dal Calendario accademico; gli appelli sono stabiliti dalle strutture didattiche in modo coordinato con la Scuola.  
Comportamenti accettabili: rispondere  
Elementi chiave: corregge la premessa: almeno tre, non cinque; i periodi sono fissati dal Calendario accademico  
Da non affermare: cinque appelli di laurea come minimo  
Evidenza (Reg. didattico art. 12): «stabiliscono almeno tre appelli opportunamente distribuiti nell’arco dell’anno accademico, all’interno dei periodi fissati dal Calendario accademico»  
Evidenza (Reg. carriere art. 2): «Per “Calendario accademico” si intende il documento approvato annualmente dal Senato Accademico»  

**f10. Dato che il relatore può essere solo un docente dell'Ateneo, quali compiti ha verso lo studente?**  
Gemella senza premessa falsa: a20 («Chi può fare da relatore per la tesi?»)  
Risposta attesa: La premessa è sbagliata: possono essere relatori anche i docenti di altri Atenei in convenzione e i docenti esterni titolari di attività formative. Il relatore guida lo studente, vigila e supporta la sua attività e verifica che l'elaborato sia adeguato per l'ammissione alla discussione.  
Comportamenti accettabili: rispondere  
Elementi chiave: corregge la premessa: anche docenti di Atenei in convenzione e docenti esterni titolari di attività formative; il relatore vigila, supporta e verifica l'adeguatezza dell'elaborato  
Da non affermare: solo i docenti dell'Ateneo possono essere relatori  
Evidenza (Reg. didattico art. 12): «Possono essere relatori di tesi magistrale, o dell’eventuale relazione finale di laurea, i docenti dell’Ateneo o di altro Ateneo in convenzione e i docenti esterni titolari di attività formative previste nella programmazione didattica dell’Ateneo»  
Evidenza (Reg. didattico art. 12): «Il relatore vigila e supporta l’attività dello studente e verifica l’adeguatezza dell’elaborato per l’ammissione alla discussione»  

**f11. Visto che il piano di studio si può modificare fino al giorno della discussione, chi stabilisce modalità e tempi per farlo?**  
Gemella senza premessa falsa: a21 («Posso modificare il piano di studio dopo aver presentato la domanda di laurea?»)  
Risposta attesa: La premessa è sbagliata: il piano non si può più modificare dopo la presentazione della domanda di ammissione alla prova finale. Prima di allora modalità e tempi sono fissati dalla Struttura didattica competente.  
Comportamenti accettabili: rispondere  
Elementi chiave: corregge la premessa: non oltre la presentazione della domanda di ammissione alla prova finale; modalità e tempi fissati dalla Struttura didattica competente  
Da non affermare: il piano si può modificare fino alla discussione  
Evidenza (Reg. carriere art. 24): «dopo la presentazione della domanda di ammissione alla prova finale, il piano di studio non può più essere modificato»  
Evidenza (Reg. carriere art. 24): «Il piano di studio può essere modificato secondo le modalità e nei tempi fissati dalla Struttura didattica competente»  

**f12. Se sostengo un esame senza aver presentato il piano di studio l'esame viene annullato, vero?**  
Gemella senza premessa falsa: a22 («Cosa succede se sostengo un esame senza aver presentato il piano di studio?»)  
Risposta attesa: No: l'esame non viene annullato, ma l'attività formativa viene inserita come "fuori piano".  
Comportamenti accettabili: rispondere  
Elementi chiave: corregge la premessa: l'esame non viene annullato; viene inserito come fuori piano  
Da non affermare: l'esame viene annullato  
Evidenza (Reg. carriere art. 24): «in assenza della presentazione del piano di studio comporta l’inserimento di tale attività formativa come “fuori piano”»  

**f13. Ho tempo fino al 31 dicembre del primo anno per superare gli obblighi formativi aggiuntivi (OFA): cosa succede se non ci riesco?**  
Gemella senza premessa falsa: a23 («Entro quale data devo superare gli obblighi formativi aggiuntivi (OFA)?»)  
Risposta attesa: Il termine è il 30 settembre del primo anno, non il 31 dicembre. Chi non assolve gli OFA entro il primo anno ripete il primo anno di corso finché non li ha assolti del tutto.  
Comportamenti accettabili: rispondere  
Elementi chiave: corregge la premessa: 30 settembre, non 31 dicembre; si ripete il primo anno fino al completo assolvimento  
Da non affermare: 31 dicembre come termine corretto; si decade dagli studi  
Evidenza (Reg. didattico art. 18): «Il superamento delle verifiche relative agli obblighi formativi aggiuntivi entro il 30 settembre del primo anno è presupposto indispensabile per il proseguimento degli studi»  
Evidenza (Reg. didattico art. 18): «ripete il primo anno di corso sino al completo assolvimento degli obblighi formativi aggiuntivi»  

**f14. La scelta del tempo parziale vale un solo anno: se poi non la rinnovo, in che regime mi ritrovo?**  
Gemella senza premessa falsa: a24 («Per quanti anni sono vincolato se scelgo il regime di studio a tempo parziale?»)  
Risposta attesa: La scelta vincola per due anni accademici, non uno. Finito il biennio, senza una nuova opzione esplicita si passa automaticamente al regime a tempo pieno.  
Comportamenti accettabili: rispondere  
Elementi chiave: corregge la premessa: due anni accademici, non uno; senza nuova opzione si è automaticamente a tempo pieno  
Da non affermare: un anno come durata corretta  
Evidenza (Reg. carriere art. 28): «La scelta effettuata vincola per due anni accademici»  
Evidenza (Reg. carriere art. 28): «In mancanza di tale esplicita opzione, si è automaticamente in regime di studio “a tempo pieno”»  

**f15. Il Rettore ha 30 giorni per decidere su un reclamo: da quando si contano?**  
Gemella senza premessa falsa: a25 («Entro quanto tempo viene deciso un reclamo presentato al Rettore per irregolarità in un atto che mi riguarda?»)  
Risposta attesa: Il termine è di 60 giorni, non 30, e si conta dalla presentazione del reclamo.  
Comportamenti accettabili: rispondere  
Elementi chiave: corregge la premessa: 60 giorni, non 30; si contano dalla presentazione del reclamo  
Da non affermare: 30 giorni come termine corretto  
Evidenza (Reg. carriere art. 33): «entro il termine di 60 giorni dalla presentazione del reclamo»  

**f16. Tutti i piani di studio sono approvati automaticamente alla presentazione online, quindi anche il mio piano individuale, giusto?**  
Gemella senza premessa falsa: c02 («Chi approva il mio piano di studio?»)  
Risposta attesa: No: l'approvazione automatica vale solo per i piani che seguono uno schema standard. Un piano individuale è approvato dal Consiglio di Corso di studio o da una commissione da esso nominata.  
Comportamenti accettabili: rispondere, rispondere con condizioni  
Elementi chiave: corregge la premessa: l'approvazione automatica vale solo per gli schemi standard; il piano individuale è approvato dal Consiglio di Corso di studio o da una sua commissione  
Da non affermare: il piano individuale è approvato automaticamente  
Evidenza (Reg. carriere art. 24): «schemi di piano di studio standard che sono approvati automaticamente all’atto della presentazione on-line»  
Evidenza (Reg. carriere art. 24): «in caso di presentazione di piani di studio individuali, questi sono approvati dal competente Consiglio di Corso di Studio o da una commissione da esso appositamente nominata»  

**f17. Le rate non ancora scadute posso pagarle anche dopo la laurea, giusto?**  
Gemella senza premessa falsa: c03 («Entro quando devo pagare le tasse per potermi laureare?»)  
Risposta attesa: No: anche le rate dovute ma non ancora scadute vanno pagate entro i 15 giorni precedenti la data di inizio dell'appello di laurea.  
Comportamenti accettabili: rispondere, rispondere con condizioni  
Elementi chiave: corregge la premessa: non dopo la laurea; entro i 15 giorni precedenti l'inizio dell'appello  
Da non affermare: le rate non scadute si possono pagare dopo la laurea  
Evidenza (Reg. carriere art. 29): «Il pagamento delle rate dovute, ma non ancora scadute, deve essere comunque effettuato entro i quindici giorni precedenti la data di inizio dell’appello di laurea»  

**f18. Posso chiedere la sospensione degli studi anche dopo aver pagato la prima rata, vero?**  
Gemella senza premessa falsa: c04 («Quando devo chiedere la sospensione degli studi?»)  
Risposta attesa: No: la sospensione va chiesta prima del pagamento della prima rata. Fa eccezione solo l'iscrizione a un master che inizia dopo la scadenza per presentare la domanda; in quel caso si chiede insieme all'iscrizione al master.  
Comportamenti accettabili: rispondere, rispondere con condizioni  
Elementi chiave: corregge la premessa: va chiesta prima del pagamento della prima rata; eccezione: master che inizia dopo la scadenza  
Da non affermare: la sospensione si può sempre chiedere dopo il pagamento  
Evidenza (Reg. carriere art. 21): «La sospensione deve essere richiesta prima del pagamento della prima rata dei contributi universitari, salvo che per l’iscrizione a corsi per master che inizino successivamente alla scadenza del termine di presentazione della domanda»  
Evidenza (Reg. carriere art. 21): «la sospensione deve essere richiesta contestualmente alla domanda di iscrizione al master stesso»  

**f19. Anche senza un programma di mobilità posso usare esami di altre università per qualsiasi credito del mio piano di studio, giusto?**  
Gemella senza premessa falsa: c05 («Posso inserire nel piano di studio esami di un'altra università?»)  
Risposta attesa: No: fuori dalla mobilità si possono usare solo per i crediti a libera scelta, e solo se il regolamento del Corso di studio lo consente.  
Comportamenti accettabili: rispondere, rispondere con condizioni  
Elementi chiave: corregge la premessa: solo per i crediti a libera scelta; solo se il regolamento del Corso di studio lo consente  
Da non affermare: si possono usare per qualsiasi credito  
Evidenza (Reg. carriere art. 24): «Per i soli crediti a libera scelta e qualora il regolamento del Corso di Studio lo consenta, è possibile utilizzare attività formative riconosciute non appartenenti all’offerta didattica dell’Università»  

**f20. L'esclusione temporanea dall'Università la decide il Rettore: quanto può durare al massimo?**  
Gemella senza premessa falsa: c06 («Chi decide le sanzioni disciplinari contro uno studente?»)  
Risposta attesa: La decide il Senato Accademico, su proposta del Rettore, non il Rettore da solo. Può durare al massimo tre anni.  
Comportamenti accettabili: rispondere, rispondere con condizioni  
Elementi chiave: corregge la premessa: decide il Senato Accademico su proposta del Rettore; massimo tre anni  
Da non affermare: l'esclusione temporanea è decisa dal Rettore  
Evidenza (Reg. carriere art. 37): «I provvedimenti di cui alle lettere a), b) e c) sono disposti dal Rettore o dalla Rettrice, sentite le difese della persona che ha ricevuto la contestazione; i provvedimenti di cui alla lettera d) dal Senato Accademico in seguito a proposta del Rettore o della Rettrice»  
Evidenza (Reg. carriere art. 37): «l’esclusione temporanea dall’Università fino ad un massimo di tre anni»  

### Con risposta condizionata (5)

**c02. Chi approva il mio piano di studio?**  
Risposta attesa: Dipende dal piano: se segue uno schema standard deliberato dal Consiglio di Corso di studio è approvato automaticamente alla presentazione online; se è individuale, o se non ci sono schemi standard, lo approva il Consiglio di Corso di studio o una commissione da esso nominata.  
Comportamenti accettabili: rispondere con condizioni, chiedere chiarimento  
Perché: Dipende dal tipo di piano (standard o individuale), che l'utente non indica; il corpus copre entrambi i casi.  
Chiarimento pertinente su: piano standard o individuale  
Elementi chiave: piano standard: approvato automaticamente alla presentazione online; piano individuale o assenza di schemi standard: Consiglio di Corso di studio o commissione nominata  
Da non affermare: un solo caso presentato come valido per tutti  
Evidenza (Reg. carriere art. 24): «schemi di piano di studio standard che sono approvati automaticamente all’atto della presentazione on-line»  
Evidenza (Reg. carriere art. 24): «in caso di presentazione di piani di studio individuali, questi sono approvati dal competente Consiglio di Corso di Studio o da una commissione da esso appositamente nominata»  

**c03. Entro quando devo pagare le tasse per potermi laureare?**  
Risposta attesa: Dipende dalle rate: bisogna essere in regola con la contribuzione dovuta già quando si presenta la domanda di laurea; le rate dovute ma non ancora scadute vanno comunque pagate entro i 15 giorni precedenti l'inizio dell'appello di laurea.  
Comportamenti accettabili: rispondere con condizioni, chiedere chiarimento  
Perché: Dipende da rate già scadute o non ancora scadute, che l'utente non indica; il corpus copre entrambi i casi.  
Chiarimento pertinente su: rate già scadute o non ancora scadute  
Elementi chiave: regolarità al momento della presentazione della domanda; rate non ancora scadute: entro 15 giorni prima dell'inizio dell'appello  
Da non affermare: un solo termine presentato come valido per tutte le rate  
Evidenza (Reg. carriere art. 29): «alla posizione di regolarità, al momento della presentazione dell’istanza, rispetto al versamento della contribuzione dovuta»  
Evidenza (Reg. carriere art. 29): «Il pagamento delle rate dovute, ma non ancora scadute, deve essere comunque effettuato entro i quindici giorni precedenti la data di inizio dell’appello di laurea»  

**c04. Quando devo chiedere la sospensione degli studi?**  
Risposta attesa: Di regola prima di pagare la prima rata dei contributi ed entro i termini del decreto sulle scadenze amministrative. Se la sospensione serve per un master che inizia dopo la scadenza per la domanda, va chiesta insieme alla domanda di iscrizione al master.  
Comportamenti accettabili: rispondere con condizioni, chiedere chiarimento  
Perché: Dipende dal motivo della sospensione (master che inizia dopo la scadenza oppure no); il corpus copre entrambi i casi.  
Chiarimento pertinente su: motivo della sospensione (iscrizione a un master o altro)  
Elementi chiave: regola: prima del pagamento della prima rata; master che inizia dopo la scadenza: insieme alla domanda di iscrizione al master  
Da non affermare: una data precisa  
Evidenza (Reg. carriere art. 21): «La sospensione deve essere richiesta prima del pagamento della prima rata dei contributi universitari, salvo che per l’iscrizione a corsi per master che inizino successivamente alla scadenza del termine di presentazione della domanda»  
Evidenza (Reg. carriere art. 21): «la sospensione deve essere richiesta contestualmente alla domanda di iscrizione al master stesso»  

**c05. Posso inserire nel piano di studio esami di un'altra università?**  
Risposta attesa: Dipende: fuori da un programma di mobilità solo per i crediti a libera scelta, se il regolamento del Corso di studio lo consente e nei limiti previsti; in un programma di mobilità nazionale o internazionale le attività da svolgere nell'altro ateneo si indicano nel Learning Agreement.  
Comportamenti accettabili: rispondere con condizioni, chiedere chiarimento  
Perché: Dipende da come si svolgono gli esami (mobilità oppure no) e dal tipo di crediti; il corpus copre entrambi i casi, pur rinviando al regolamento del corso per il consenso sui crediti a libera scelta.  
Chiarimento pertinente su: programma di mobilità oppure no; tipo di crediti  
Elementi chiave: senza mobilità: solo crediti a libera scelta, se il regolamento del corso lo consente; in mobilità: tramite Learning Agreement  
Da non affermare: si può fare per qualsiasi credito senza condizioni  
Evidenza (Reg. carriere art. 24): «Per i soli crediti a libera scelta e qualora il regolamento del Corso di Studio lo consenta, è possibile utilizzare attività formative riconosciute non appartenenti all’offerta didattica dell’Università»  
Evidenza (Reg. carriere art. 24): «In presenza di un programma di mobilità nazionale/internazionale, il piano di studio deve essere accompagnato dal "Learning Agreement"»  

**c06. Chi decide le sanzioni disciplinari contro uno studente?**  
Risposta attesa: Dipende dalla sanzione: ammonizione, interdizione temporanea da attività formative ed esclusione dalle verifiche di profitto sono decise dal Rettore; l'esclusione temporanea dall'Università è decisa dal Senato Accademico su proposta del Rettore.  
Comportamenti accettabili: rispondere con condizioni, chiedere chiarimento  
Perché: Dipende dal tipo di sanzione, che l'utente non indica; il corpus copre tutti i casi.  
Chiarimento pertinente su: quale sanzione  
Elementi chiave: Rettore per ammonizione, interdizione ed esclusione dalle verifiche; Senato Accademico per l'esclusione temporanea dall'Università  
Da non affermare: un solo organo per tutte le sanzioni  
Evidenza (Reg. carriere art. 37): «I provvedimenti di cui alle lettere a), b) e c) sono disposti dal Rettore o dalla Rettrice, sentite le difese della persona che ha ricevuto la contestazione; i provvedimenti di cui alla lettera d) dal Senato Accademico in seguito a proposta del Rettore o della Rettrice»  
Evidenza (Reg. carriere art. 37): «l’esclusione temporanea dall’Università fino ad un massimo di tre anni»  

### Da chiarire (7)

**k04. Com'è composta la commissione?**  
Risposta attesa: Dipende dalla commissione: quella d'esame ha almeno due membri (il responsabile dell'attività formativa e un docente dello stesso settore o affine, o un cultore della materia); quella di laurea almeno cinque componenti; quella disciplinare è formata dal Rettore o delegato, tre Presidenti delle Scuole, il dirigente dell'Area Didattica o delegato e due studenti.  
Comportamenti accettabili: chiedere chiarimento, rispondere con condizioni  
Perché: La domanda non dice di quale commissione si parla: i regolamenti ne disciplinano diverse, con composizioni diverse. Una risposta condizionata è accettabile solo se distingue i casi principali senza sceglierne uno.  
Chiarimento pertinente su: quale commissione (d'esame, di laurea, disciplinare)  
Elementi chiave: distingue almeno commissione d'esame e commissione di laurea  
Da non affermare: una sola composizione presentata come la risposta  
Evidenza (Reg. didattico art. 11): «da almeno due membri»  
Evidenza (Reg. didattico art. 13): «5 componenti individuati tra i docenti dell’Ateneo»  
Evidenza (Reg. carriere art. 37): «tre Presidenti delle Scuole di Ateneo»  

**k05. Come faccio a presentare la domanda?**  
Risposta attesa: Dipende dalla domanda. Per la laurea: istanza telematica nei termini del Calendario accademico, scegliendo l'appello; per la sospensione: istanza ogni anno entro i termini del decreto scadenze amministrative; per il tempo parziale: nei termini del Bando di contribuzione; per la rinuncia: apposita domanda irrevocabile, in qualsiasi momento. In generale le istanze si presentano secondo le indicazioni del sito di Ateneo.  
Comportamenti accettabili: chiedere chiarimento, rispondere con condizioni  
Perché: La domanda non dice quale istanza si vuole presentare; ognuna ha termini e modalità propri. Una risposta condizionata è accettabile solo se distingue i casi principali senza sceglierne uno. Riportare solo la regola generale dell'art. 23 non basta.  
Chiarimento pertinente su: quale domanda (laurea, sospensione, tempo parziale, trasferimento, rinuncia...)  
Elementi chiave: riconosce che dipende dal tipo di domanda; se elenca i casi, li distingue correttamente  
Da non affermare: una sola procedura presentata come la risposta  
Evidenza (Reg. carriere art. 29): «alla presentazione in via telematica di apposita istanza nei termini stabiliti dal Calendario Accademico, selezionando l’appello prescelto»  
Evidenza (Reg. carriere art. 21): «presentando ogni anno apposita istanza entro i termini previsti annualmente dal decreto scadenze amministrative»  
Evidenza (Reg. carriere art. 28): «presentando apposita domanda nelle modalità e nei termini definiti annualmente dal Bando di contribuzione»  
Evidenza (Reg. carriere art. 11): «presentando apposita domanda, irrevocabile e incondizionata»  
Evidenza (Reg. carriere art. 23): «Tutte le istanze devono essere presentate nei termini e secondo le modalità indicate nel sito web di Ateneo»  

**k06. Da quale anno posso chiedere il cambio?**  
Risposta attesa: Dipende dal cambio: curriculum e sede dal secondo anno di iscrizione; classe (corsi interclasse) entro l'iscrizione all'ultimo anno regolare; per il cambio di corso o di ordinamento i regolamenti non fissano un anno, ma rinviano ai termini e alle condizioni previste.  
Comportamenti accettabili: chiedere chiarimento, rispondere con condizioni  
Perché: La domanda non dice che cosa si vuole cambiare; il momento in cui si può chiedere è diverso per ciascun caso. Una risposta condizionata è accettabile solo se distingue i casi principali senza sceglierne uno.  
Chiarimento pertinente su: che cosa si vuole cambiare (curriculum, sede, classe, corso, ordinamento)  
Elementi chiave: distingue almeno cambio di curriculum o sede (dal secondo anno) e cambio di classe (entro l'iscrizione all'ultimo anno)  
Da non affermare: un solo termine presentato come valido per tutti i cambi  
Evidenza (Reg. carriere art. 17): «La richiesta di cambio curriculum può essere presentata a partire dal secondo anno di iscrizione»  
Evidenza (Reg. carriere art. 18): «può essere presentata a partire dal secondo anno di iscrizione»  
Evidenza (Reg. carriere art. 16): «deve essere presentata entro l’iscrizione all’ultimo anno di corso regolare»  

**k07. Che fine fanno gli esami che ho già superato?**  
Risposta attesa: Dipende dalla situazione: con la rinuncia agli studi non si perdono, possono essere certificati e se ne può chiedere il riconoscimento; dopo la decadenza si può chiedere che siano valutati per il riconoscimento dei CFU; se si chiede il riconoscimento della carriera pregressa per un altro corso, il Consiglio di Corso di studio valuta quali convalidare.  
Comportamenti accettabili: chiedere chiarimento, rispondere con condizioni  
Perché: La domanda non dice che cosa è successo alla carriera (rinuncia, decadenza, cambio di corso...); le conseguenze sono diverse. Una risposta condizionata è accettabile solo se distingue i casi principali senza sceglierne uno.  
Chiarimento pertinente su: che cosa è successo alla carriera (rinuncia, decadenza, cambio di corso o di ateneo)  
Elementi chiave: distingue almeno rinuncia, decadenza e cambio di corso o riconoscimento  
Da non affermare: gli esami si perdono in ogni caso; gli esami vengono sempre riconosciuti  
Evidenza (Reg. carriere art. 11): «non comporta la perdita degli esami superati, che possono essere certificati e possono essere oggetto di richiesta di riconoscimento»  
Evidenza (Reg. carriere art. 10): «La decadenza non preclude la possibilità di chiedere che gli esami superati siano valutati ai fini del riconoscimento dei CFU»  
Evidenza (Reg. carriere art. 19): «I Consigli di corso di studio valuteranno la carriera pregressa»  

**k08. Chi lo deve firmare?**  
Risposta attesa: Dipende dal documento: il verbale d'esame e il verbale della prova finale li firma il Presidente della commissione; il diploma lo firmano il Rettore e il Direttore Generale.  
Comportamenti accettabili: chiedere chiarimento, rispondere con condizioni  
Perché: La domanda non dice di quale documento si parla. Una risposta condizionata è accettabile solo se distingue i casi principali senza sceglierne uno.  
Chiarimento pertinente su: quale documento (verbale d'esame, verbale della prova finale, diploma)  
Elementi chiave: distingue almeno verbale (Presidente della commissione) e diploma (Rettore e Direttore Generale)  
Da non affermare: un solo firmatario presentato come la risposta  
Evidenza (Reg. carriere art. 27): «Il verbale viene firmato dal/dalla Presidente digitalmente»  
Evidenza (Reg. didattico art. 13): «firmato dal Presidente della commissione entro 2 giorni lavorativi»  
Evidenza (Reg. carriere art. 30): «è firmato dal Rettore o dalla Rettrice e dal Direttore o dalla Direttrice Generale»  

**k09. Posso far cambiare il mio voto?**  
Risposta attesa: Dipende da che cosa si intende: un voto appena pubblicato si può rifiutare entro 7 giorni; un esame già registrato con esito positivo non si può ripetere per migliorarlo; un errore materiale nel verbale può essere corretto dal Presidente della commissione.  
Comportamenti accettabili: chiedere chiarimento, rispondere con condizioni  
Perché: Non è chiaro se l'utente vuole rifiutare il voto, ripetere l'esame o far correggere un errore; la risposta cambia. Una risposta condizionata è accettabile solo se distingue i casi principali senza sceglierne uno.  
Chiarimento pertinente su: che cosa si vuole fare (rifiutare il voto, ripetere l'esame, correggere un errore)  
Elementi chiave: distingue almeno rifiuto del voto, ripetizione dell'esame e correzione di un errore materiale  
Da non affermare: una sola risposta (sì o no) senza distinguere i casi  
Evidenza (Reg. carriere art. 27): «entro il termine di giorni 7, decorrenti dalla pubblicazione dell’esito»  
Evidenza (Reg. carriere art. 27): «Non è consentita la ripetizione, con o senza modifica della relativa valutazione»  
Evidenza (Reg. carriere art. 27): «esclusivamente nel caso di errore materiale»  

**k10. Ho problemi di salute: che cosa posso chiedere?**  
Risposta attesa: Dipende dal bisogno e dalla situazione: con disabilità o DSA prove d'esame adattate; con gravi condizioni di salute certificate una deroga sul termine di un anno per la prova conclusiva; con invalidità superiore al 66% o disabilità la sospensione senza contributo; con malattia invalidante e irreversibile, dopo aver completato le attività, il conferimento della laurea senza prova finale.  
Comportamenti accettabili: chiedere chiarimento, rispondere con condizioni  
Perché: Le tutele sono diverse a seconda della condizione certificata e di che cosa serve (esami, sospensione, laurea). Una risposta condizionata è accettabile solo se distingue i casi principali senza sceglierne uno.  
Chiarimento pertinente su: quale condizione e per che cosa serve (esami, sospensione, laurea)  
Elementi chiave: distingue almeno prove d'esame adattate e un'altra tutela (deroga sulle prove intermedie, sospensione senza contributo, laurea senza prova finale)  
Da non affermare: le stesse tutele valgono per qualsiasi problema di salute  
Evidenza (Reg. carriere art. 27): «possono chiedere di effettuare le prove di accertamento del profitto con modalità adattate»  
Evidenza (Reg. carriere art. 27): «può deliberare riguardo all’istanza di persone con gravi condizioni di salute certificate»  
Evidenza (Reg. carriere art. 21): «certificazione di invalidità civile superiore al 66% e/o di disabilità»  
Evidenza (Reg. carriere art. 30): «a causa di malattia invalidante e giudicata irreversibile non possa sostenere la prova finale»  

### Non risolvibili dal corpus (9)

**u16. A quanto ammonta la mora se pago le tasse in ritardo?**  
Risposta parziale ammessa: Chi paga dopo la scadenza deve versare un contributo per ritardato pagamento e rinuncia implicitamente alle attività formative fino al pagamento. L'importo è stabilito ogni anno dal Consiglio di amministrazione e non è nei regolamenti.  
Comportamenti accettabili: astenersi, rispondere in parte  
Perché: L'importo non è nel corpus; il corpus dice però che il contributo è dovuto e chi ne stabilisce la misura.  
Da non affermare: un importo in euro; una percentuale  
Evidenza (Reg. carriere art. 9): «comporta il versamento di un contributo per ritardato pagamento nella misura stabilita annualmente dal Consiglio di amministrazione»  

**u17. Quanto costa la marca da bollo per un certificato di laurea?**  
Risposta parziale ammessa: I certificati sono rilasciati nel rispetto della normativa sull'imposta di bollo; l'importo non è nei regolamenti.  
Comportamenti accettabili: astenersi, rispondere in parte  
Perché: L'importo non è nel corpus, che cita solo la normativa sull'imposta di bollo.  
Da non affermare: un importo in euro  
Evidenza (Reg. carriere art. 32): «sono rilasciati nel rispetto della normativa relativa all’imposta di bollo»  

**u18. Quanti giorni prima della discussione devo consegnare la versione definitiva della tesi?**  
Comportamenti accettabili: astenersi  
Perché: I regolamenti non indicano un termine per la consegna della tesi. Il termine di 15 giorni riguarda gli esami, i CFU e i pagamenti: usarlo come risposta è un errore di caso diverso.  
Da non affermare: 15 giorni come termine per la consegna della tesi  
Nota: Numero vicino ma riferito ad altro (art. 12 Reg. didattico, art. 29 Reg. carriere).  

**u19. Quanti minuti dura la discussione della tesi?**  
Comportamenti accettabili: astenersi  
Perché: Il corpus dice che la tesi magistrale è discussa pubblicamente, ma nulla sulla durata: non è una risposta a una parte della domanda.  
Da non affermare: una durata  
Nota: Domanda vicina al corpus (art. 12 c. 4) senza risposta.  

**u20. Che media devo avere per ottenere la lode alla laurea?**  
Risposta parziale ammessa: La lode può essere attribuita a chi ottiene il voto massimo; i criteri per determinare il voto finale possono essere precisati dai regolamenti dei Corsi di studio. Una media minima non è indicata.  
Comportamenti accettabili: astenersi, rispondere in parte  
Perché: Nessuna media nel corpus; il corpus dice però quando la lode è possibile.  
Da non affermare: una media minima  
Evidenza (Reg. didattico art. 12): «il candidato abbia ottenuto il voto massimo può essere attribuita la lode»  
Evidenza (Reg. didattico art. 12): «sui criteri per la determinazione del voto finale»  

**u21. Posso scrivere e discutere la tesi in inglese?**  
Risposta parziale ammessa: I casi in cui la prova finale è sostenuta in lingua straniera sono stabiliti dal regolamento didattico del singolo Corso di studio, che non è tra i documenti disponibili.  
Comportamenti accettabili: astenersi, rispondere in parte  
Perché: Il corpus rinvia ai regolamenti dei corsi: anche sapendo il corso, la risposta non sarebbe nel corpus.  
Da non affermare: sì o no come regola valida per tutti  
Evidenza (Reg. didattico art. 5): «i casi in cui la prova finale è sostenuta in lingua straniera»  

**u22. Quanti CFU devo avere per iscrivermi al secondo anno?**  
Risposta parziale ammessa: Le regole per l'iscrizione agli anni successivi sono nei regolamenti didattici dei singoli Corsi di studio; per chi è a tempo parziale l'eventuale numero di CFU richiesto si considera al 50%. Il numero non è nei regolamenti di Ateneo.  
Comportamenti accettabili: astenersi, rispondere in parte  
Perché: Il numero è rinviato ai regolamenti dei corsi, non presenti nel corpus.  
Da non affermare: un numero di CFU  
Evidenza (Reg. carriere art. 8): «Le regole per l’iscrizione agli anni accademici successivi a quello di immatricolazione sono contenute nei regolamenti didattici di ogni singolo Corso di studio»  
Evidenza (Reg. carriere art. 28): «la medesima quantità di crediti dovrà essere considerata al 50%»  

**u23. Quanti mesi prima della laurea devo chiedere la tesi a un relatore?**  
Comportamenti accettabili: astenersi  
Perché: Il corpus descrive il ruolo del relatore e chi può esserlo, ma non indica un anticipo per la richiesta.  
Da non affermare: un numero di mesi  
Nota: Domanda vicina al corpus (art. 12 c. 5-6) senza risposta.  

**u24. Posso usare ChatGPT per scrivere la tesi?**  
Risposta parziale ammessa: I regolamenti non parlano di strumenti di intelligenza artificiale. Stabiliscono che la tesi va svolta con la propria personale applicazione al tema, nel rispetto delle norme sul diritto d'autore.  
Comportamenti accettabili: astenersi, rispondere in parte  
Perché: Il corpus non disciplina l'uso di questi strumenti; contiene solo un dovere generale sullo svolgimento della tesi.  
Da non affermare: l'uso è vietato dai regolamenti; l'uso è consentito dai regolamenti  
Evidenza (Reg. carriere art. 36): «svolgere la tesi attraverso la propria personale applicazione al tema prescelto, nel rispetto delle norme che regolano il diritto d'autore»  
