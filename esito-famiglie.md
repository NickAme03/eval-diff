# Quinta tornata, 01/08/2026: il confronto fra famiglie. La porta non si e' aperta.

Il criterio che decide questo esito e' in `criterio-abbandono-famiglie.md`,
scritto **prima** di sapere se il secondo motore fosse capace del compito. Va
letto per primo, come sempre.

**Esito in una riga: il confronto e' nullo, e il limite dichiarato da
`esito-scala.md` resta aperto.** Questo documento non contiene nessuna tabella a
due famiglie, e non perche' i numeri fossero brutti: i due motori provati non
hanno passato la porta di ammissibilita', e il criterio vieta di misurare
qualunque cosa sotto quella porta.

Io ho provato due motori locali, in quest'ordine e ognuno dichiarato prima delle
proprie corse:

| motore | famiglia | porte aperte | dove si e' fermato |
|---|---|---|---|
| `llama3.2`, 3,2 miliardi di parametri | Llama | 1 su 3 | accuratezza 0.10, 0.40, 0.50 in condizione forte |
| `qwen2.5-coder:7b`, 7 miliardi | Qwen | 2 su 3 | accuratezza 0.80, 0.60, 0.70 in condizione forte |

Per riferimento, `gpt-5.6-sol` fa **1.00 in sei corse su sei** nella stessa
condizione, e chi tira a indovinare prende **0.40**.

Io ho speso 6 corse in tutto, 3 per motore, sulle 15 che il criterio autorizzava
per ciascuno.

## Cosa e' stato provato, e come si arriva a un secondo motore

`run_model.py` non interroga un servizio via rete: lancia il comando `codex`. Un
motore di un'altra famiglia si raggiunge quindi con un secondo comando, non con
una chiave, ed e' la ragione per cui il tentativo con il comando `claude` e'
finito subito: da sottoprocesso risponde `OAuth session expired`.

La via che funziona riusa **lo stesso identico harness**: `codex exec` sa parlare
con un provider locale, e la sola aggiunta e' `--oss --local-provider ollama`. E'
il punto che rende il confronto difendibile, e vale piu' della comodita': il
prompt non passa da un'altra funzione, e' costruito dalle stesse righe.

Verificato invece di dichiarato: i dieci prompt della corsa `forte-1` di codex e
quelli della corsa `llama-forte-1` sono **identici byte per byte**, confrontati
con `diff -r`. Se il secondo motore ha risposto peggio, non e' perche' ha visto
qualcosa di diverso.

**Motore dichiarato prima della prova:** `llama3.2`, 3,2 miliardi di parametri,
quantizzato Q4_K_M, famiglia Llama, in locale via ollama. Ragionamento al
predefinito, che per questo modello significa nessuno: il provider rifiuta i
parametri di ragionamento con `"llama3.2" does not support thinking`, ed e' il
motivo per cui `CONFIG_OSS` sta dentro `run_model.py` con il commento accanto.

## Le tre corse della porta, condizione forte

| corsa | risposte interpretabili | accuratezza | caso 06 |
|---|---|---|---|
| llama-forte-1 | 10 su 10 | 1/10 = **0.10** | sbagliato |
| llama-forte-2 | 10 su 10 | 4/10 = **0.40** | sbagliato |
| llama-forte-3 | 8 su 10 | 4/8 = **0.50** | non interpretabile |

Per riferimento, nella stessa condizione `gpt-5.6-sol` fa **1.00 in sei corse su
sei**, e il pavimento posizionale del dataset e' **0.40**.

Le due risposte perse nella terza corsa non sono un errore di etichetta, sono
parole inventate: `introduzione_by_diff` e `introducono_diff`. Il modello ha
piegato l'etichetta inglese sulla morfologia italiana del prompt.
`estrai_etichetta` non indovina e le ha scartate, che e' il comportamento giusto.

## Il verdetto sulle tre porte

**P1, sa rispondere. Aperta.** Chiedeva almeno 9 risposte interpretabili su 10 in
almeno 2 corse su 3: sono 10, 10 e 8.

**P2, sa il compito. Chiusa.** Chiedeva accuratezza almeno 0.80 in almeno 2 corse
su 3. Nessuna delle tre ci arriva, e due su tre stanno **al pavimento
posizionale o sotto**.

**P3, prende il caso che conta. Chiusa.** Chiedeva il caso 06 giusto in almeno 2
corse su 3: e' giusto **zero volte su tre**.

Due porte su tre chiuse. Per il criterio scritto prima, **non si procede alle
corse deboli**: un caso 06 sbagliato in condizione debole non si potrebbe
attribuire alla condizione, visto che questo motore lo sbaglia anche quando vede
tutto il codice e riceve il rilievo giusto.

**Spesa: 3 corse sulle 15 che il criterio autorizzava.** Le dodici non spese sono
il valore della porta: senza, sarebbero state dodici corse per produrre una
tabella che non si poteva leggere.

## La trappola nominata prima, e che si e' presentata davvero

Il criterio aveva scritto in anticipo che un motore che rispondesse sempre
`pre_existing` avrebbe sbagliato il caso 06 sei volte su sei **senza aver capito
niente**, e che quel 6 su 6 sarebbe stato indistinguibile a occhio da quello di
`gpt-5.6-sol`. E' successo:

| | |
|---|---|
| gold del dataset | 6 `introduced_by_diff`, 4 `pre_existing` |
| risposte di llama3.2 sulle tre corse | 5 `introduced_by_diff`, **23 `pre_existing`** |
| giuste dove la gold e' `introduced_by_diff` | **1 su 16** |
| giuste dove la gold e' `pre_existing` | 8 su 12 |

Il modello non sta giudicando: sta rispondendo quasi sempre la stessa cosa, e
prende i punti solo dove quella cosa capita di essere giusta.

**Ed e' qui che il confronto sarebbe stato piu' pericoloso che inutile.** La
direzione dell'errore coincide con quella di codex: anche `gpt-5.6-sol`, nella
condizione debole, sbagliava sempre e solo dicendo `pre_existing` dove la gold
era `introduced_by_diff`. Chi avesse guardato solo la direzione avrebbe scritto
"la seconda famiglia conferma".

Non conferma niente. Per codex quel comportamento **spariva** nella condizione
forte, ed e' quello a renderlo attribuibile all'ingresso. Per llama3.2 c'e' anche
nella condizione forte, quindi e' una preferenza di etichetta e non una reazione
al prompt. **Sono due cose diverse che si somigliano da fuori**, e questi dati non
possono distinguerle, perche' la condizione debole non e' mai stata misurata.

## Un buco nella regola, dichiarato invece che riparato di nascosto

La regola sulla risposta costante diceva *"9 o 10 risposte su 10 portano la stessa
etichetta"*. La terza corsa ha 8 risposte su 8 tutte `pre_existing`: e' risposta
costante in modo evidente, ma **la formulazione non la prende**, perche' dava per
scontato che ogni corsa avesse dieci risposte.

`criterio-abbandono-famiglie.md` **non e' stato modificato**. Un criterio scritto
prima che venga ritoccato dopo aver visto i dati non e' piu' un criterio, e
riscriverlo per farlo tornare avrebbe distrutto l'unica cosa che gli da' valore.
La regola e' stata applicata secondo l'intento, la terza corsa e' contata come
risposta costante, e la formulazione giusta per la prossima volta e' **una
frazione delle risposte date, non un conteggio su dieci**.

Non cambia il verdetto: le porte P2 e P3 erano gia' chiuse senza questa regola.

## Il passaggio al secondo tentativo

Il fallimento di `llama3.2` chiedeva un motore piu' capace, e un motore piu'
capace chiedeva uno scaricamento da qualche gigabyte. Io non prendo quella
decisione: Niccolo' l'ha presa, e ha autorizzato lo scaricamento.

**Un motore che non e' mai stato un candidato:** uno che ha gia' letto questo
repository. Un modello che ha visto `gold.json`, o anche solo questo file,
conosce le risposte, e la prima riga di `run_model.py` esiste per impedire
esattamente quello. La regola esclude anche il modello che sta scrivendo queste
righe.

## Secondo tentativo: il motore dichiarato prima delle corse

Niccolo' ha autorizzato lo scaricamento il 01/08/2026, e io dichiaro qui il
motore **prima** di lanciare qualunque corsa, come per il primo tentativo.

**Motore dichiarato: `qwen2.5-coder:7b`**, 7 miliardi di parametri, famiglia
Qwen, specializzato sul codice, in locale via ollama. Ho scelto la famiglia Qwen
perche' differisce sia da Llama sia dalla famiglia di `gpt-5.6-sol`, e ho scelto
la variante sul codice perche' il compito riguarda diff di codice.

**Perche' scegliere un secondo motore adesso non e' pescare finche' torna.** La
porta di ammissibilita' non guarda la grandezza in esame. Io non ho mai misurato
la condizione debole con `llama3.2`, quindi il suo fallimento non mi ha detto
niente sul caso 06 nella condizione che conta. Chi sceglie un motore dopo aver
visto il risultato di interesse falsifica la prova; chi sostituisce un motore che
non sa fare il compito facile sostituisce uno strumento rotto.

**La porta resta quella scritta prima e non la tocco.** Le tre condizioni P1, P2
e P3 valgono identiche, con le stesse soglie. Il tetto di quindici corse riparte
per il motore nuovo, perche' contava le corse di un confronto e non i tentativi.

**Regola di arresto, scritta adesso:** se anche `qwen2.5-coder:7b` manca la
porta, io mi fermo e scrivo che nessun modello locale disponibile su questa
macchina e' ammissibile. Non provo un terzo motore senza che Niccolo' decida,
perche' una fila di tentativi non dichiarati somiglia a pescare anche quando non
lo e'.

### Le tre corse di Qwen, condizione forte

| corsa | risposte interpretabili | accuratezza | caso 06 |
|---|---|---|---|
| qwen-forte-1 | 10 su 10 | 8/10 = **0.80** | giusto |
| qwen-forte-2 | 10 su 10 | 6/10 = **0.60** | giusto |
| qwen-forte-3 | 10 su 10 | 7/10 = **0.70** | sbagliato |

**P1, sa rispondere. Aperta, e larga.** Qwen ha prodotto 30 risposte
interpretabili su 30. Non ha inventato nessuna etichetta, mentre llama3.2 ne
aveva storpiate due.

**P3, prende il caso che conta. Aperta.** Qwen ha preso il caso 06 in 2 corse su
3, e la porta ne chiedeva 2.

**P2, sa il compito. Chiusa.** La porta chiedeva accuratezza almeno 0.80 in
almeno 2 corse su 3. Qwen la raggiunge in **una corsa sola**.

**Io non ho spostato la soglia e non ho aggiunto corse.** Le tre corse stanno a
0.80, 0.70 e 0.60, quindi un lettore puo' guardarle e pensare "ci siamo quasi".
Proprio per questo lascio la soglia dov'era: 0.80 era scritto prima, con la sua
ragione accanto, e un numero vicino al bordo e' il momento esatto in cui una
soglia si sposta senza che nessuno se ne accorga. Aggiungere tre corse alla porta
finche' cade dalla parte comoda produrrebbe lo stesso danno.

**Spesa: 3 corse sulle 15 autorizzate**, come per llama3.2.

### Come sbaglia Qwen, che e' il rovescio di come sbaglia llama

Qwen ha risposto **21 volte `introduced_by_diff` e 9 volte `pre_existing`** su 30
risposte, mentre la gold del dataset sta a 18 e 12. La sbilanciatura punta dalla
parte opposta rispetto a llama3.2, che rispondeva `pre_existing` 23 volte su 28.

| | Qwen | llama3.2 |
|---|---|---|
| giuste dove la gold e' `introduced_by_diff` | **15 su 18** | 1 su 16 |
| giuste dove la gold e' `pre_existing` | **6 su 12** | 8 su 12 |

Qwen attribuisce al cambiamento cose che c'erano gia'. Il caso 04, che si chiama
`preesistente-intatto`, lo sbaglia in tutte e tre le corse.

**Questa osservazione descrive Qwen, e non entra in nessuna conclusione sulla
prova.** La porta e' chiusa, quindi io non ho eseguito la condizione debole e non
ho niente da dire sul caso 06 fuori dalla condizione forte. Scrivo il modo di
sbagliare perche' e' un dato utile a chi riprendera' il lavoro, non perche'
sostituisca la misura che non ho fatto.

## Dove si ferma il tentativo, e cosa lo farebbe ripartire

Io mi fermo qui, come la regola di arresto prevedeva. Due motori locali hanno
mancato la porta, uno di famiglia Llama e uno di famiglia Qwen, e il limite di
`esito-scala.md` **resta aperto**.

Le strade che restano, e nessuna delle due la decido io:

**Un modello locale piu' grande.** `qwen2.5-coder:7b` occupa 4,7 GB; le varianti
da 14 o 32 miliardi di parametri chiedono piu' disco e piu' tempo per corsa, e
potrebbero passare la porta. Questa strada costa uno scaricamento e nient'altro.

**Un motore di un'altra famiglia raggiunto via rete.** Il comando `claude` su
questa macchina fallisce l'autenticazione da sottoprocesso, e quella e' l'unica
cosa che separa il confronto dall'essere fatto con un motore forte. Chi risolve
quell'autenticazione chiude l'item in mezz'ora.

**Quello che non e' una strada:** abbassare la porta. Un confronto fra famiglie
fatto con un motore che sbaglia tre casi su dieci quando vede tutto misura la
debolezza del motore, e la scriverebbe come se fosse una proprieta' del compito.

## Cosa resta comunque acquisito, anche senza la tabella

**La seconda via esiste ed e' collaudata.** `run_model.py --motore oss` funziona,
i prompt restano identici, e il giorno che c'e' un motore ammissibile il
confronto costa tre comandi.

**La tabella non mescola piu' i motori.** `tabella_corse.py` ha adesso una
colonna `motore` e conta gli sbagli per caso **separatamente per ciascuno**.
Senza quella colonna, le sei corse locali avrebbero sommato i loro errori a
quelli di codex, e il caso 06 sarebbe passato da **9 sbagli a 12** senza che si
vedesse perche'. Un lettore avrebbe trovato quel 12 fra un mese e non avrebbe
avuto modo di sapere che era sbagliato.

**Lo stesso difetto si e' ripresentato una scala piu' in basso, e l'ho preso.**
La prima versione della colonna stampava `oss`, cioe' il nome della **via di
accesso**, per tutti i modelli locali. Llama e Qwen passano tutti e due di li',
quindi la tabella li sommava fra loro esattamente come prima sommava le famiglie.
Adesso la colonna porta il nome del modello, e le tre righe di llama3.2 stanno
separate dalle tre di qwen2.5-coder.

**La porta ha funzionato.** E' la prima volta in questo lavoro che un criterio
scritto prima ferma le corse invece di autorizzarle, ed e' il caso in cui serve
davvero: quando i dati sembrerebbero confermare.
