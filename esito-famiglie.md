# Quinta tornata, 01/08/2026: il confronto fra famiglie. La porta non si e' aperta.

Il criterio che decide questo esito e' in `criterio-abbandono-famiglie.md`,
scritto **prima** di sapere se il secondo motore fosse capace del compito. Va
letto per primo, come sempre.

**Esito in una riga: il confronto e' nullo, e il limite dichiarato da
`esito-scala.md` resta aperto.** Questo documento non contiene nessuna tabella a
due famiglie, e non perche' i numeri fossero brutti: nessuno dei quattro
allestimenti provati ha passato la porta di ammissibilita', e il criterio vieta
di misurare qualunque cosa sotto quella porta.

Io ho provato quattro allestimenti, in quest'ordine e ognuno dichiarato prima
delle proprie corse:

| allestimento | ragionamento | misurato | **fascia vera** | contro la soglia 0.80 |
|---|---|---|---|---|
| `llama3.2`, via `codex exec` | nessuno | 9/28 = 0.32 | 0.18 - 0.52 | sotto |
| `qwen2.5-coder:7b`, via `codex exec` | nessuno | 21/30 = 0.70 | 0.52 - 0.84 | **non determinato** |
| `qwen2.5-coder:14b`, via `codex exec` | nessuno | 16/25 = 0.64 | 0.44 - 0.80 | **non determinato** |
| `claude-opus-5`, via `claude -p` | nessuno, misurato | 18/30 = 0.60 | 0.42 - 0.76 | sotto |

Io ho speso 12 corse in tutto, 3 per allestimento, sulle 15 che il criterio
autorizzava per ciascuno. `py -3 fascia_tassi.py` ricalcola tutte le fasce.

## Due cose che ho sbagliato scrivendo questo file, e che ho corretto dopo

Niccolo' le ha trovate tutte e due, la sera stessa, leggendo i numeri che gli
avevo messo davanti. Stanno in cima e non in fondo perche' cambiano come si legge
tutto il resto.

### Primo: "bocciato" dove il dato dice "non determinato"

Una accuratezza misurata su 30 risposte non e' il valore del motore: e' il centro
di una fascia larga. Per `qwen2.5-coder:7b` quella fascia va da 0.52 a 0.84, e
**la soglia 0.80 ci sta dentro.** Il suo tasso vero potrebbe essere sopra la
soglia.

La porta e' stata applicata come era scritta, e quella parla di corse osservate,
quindi il verdetto operativo resta valido: senza due corse su tre a 0.80, non si
procede. Ma **la frase "questo motore non arriva a 0.80" non e' sostenuta**, e
dove l'avevo scritta era troppo forte. I verdetti diventano tre e non due:
fascia tutta sotto e' bocciato, tutta sopra e' ammesso, **a cavallo e' non
determinato e va scritto cosi'.**

Con tre corse su dieci casi la fascia e' larga circa 0.32. Per stringerla
abbastanza da decidere un motore che vale davvero 0.70 contro una soglia di 0.80
servono **cento risposte, cioe' dieci corse**. Il conto sta in `fascia_tassi.py`
e si rifa' in un secondo.

### Secondo, ed e' il piu' grosso: codex non e' un concorrente, e' il metro

**Il dataset e' tarato su codex, e questo file lo metteva in tabella accanto agli
altri come se fossero avversari alla pari.** Non lo sono.

`criterio-abbandono-scala.md`, scritto prima delle fixture, dice che un caso
sbagliato **anche nella condizione forte** va sospettato come fixture ambigua ed
**escluso**. Cioe': la condizione forte di codex era la definizione operativa di
"caso equo". E i cinque casi grandi sono stati costruiti guardando dove codex
debole si rompeva: il caso 06 ha 35 righe di distanza fra la modifica e la riga
del rilievo perche' **35 era la distanza che rompeva codex**, non perche' 35
venga dal problema.

Quindi **trovare che codex fa 1.00 nella condizione forte non e' una scoperta su
codex: e' il bersaglio di progetto del dataset, verificato.** Un altro motore su
quel dataset non viene misurato in assoluto, viene misurato su quanto somiglia a
codex.

A difesa del lavoro, e senza sconti: quella regola di esclusione **non e' mai
scattata**, nessuna fixture e' stata buttata. La taratura sta nel progetto, non
in una potatura dei dati.

**Cosa cade:** qualunque classifica fra motori costruita su questi numeri, mia
compresa. **Cosa resta in piedi:** il risultato principale dell'eval, cioe' il
caso 06 sbagliato 9 volte su 9 quando il modello non vede il codice e riceve un
rilievo che attribuisce male la causa. Quello e' un confronto fra due condizioni
**dello stesso motore**, e la taratura non lo tocca.

**Nessuna delle due correzioni si ripara con piu' corse.** Le corse restringono
le fasce, e la prima cosa la sistemerebbero. La seconda no: la circolarita' non e'
rumore.

## La riga da leggere prima di tutte le altre

**Questa tabella elenca allestimenti, non modelli, e le sue accuratezze non si
confrontano fra loro.** Gli allestimenti differiscono per due cose oltre al
modello: il regime di ragionamento e l'harness che li guida. `codex exec` gira a
sforzo alto, i modelli locali girano a sforzo nullo perche' il provider rifiuta i
parametri di ragionamento, e su `claude -p` la leva `--effort` **non risponde**,
il che e' misurato piu' avanti e non supposto. Le corse di Claude passano inoltre
per un harness diverso, con il proprio prompt di sistema.

**Uno dei due squilibri e' stato misurato e non regge il risultato.** Io ho fatto
girare codex a ragionamento **spento** nella condizione forte, quattro corse: fa
**1.00 in tutte e quattro**, quaranta risposte e zero errori, identico a codex che
ragiona. Quindi la soglia della porta non chiedeva ragionamento, e negarlo agli
altri tre allestimenti non gli ha negato il traguardo. Il conto sta piu' avanti,
sotto "Il controllo che pareggia il confronto".

Resta invece intero il secondo squilibrio, l'harness, e resta la regola: le
colonne non si sommano e non si classificano.

Quindi una frase come *"questo modello non sa fare il compito"* qui **non e'
sostenibile**, e dove l'ho scritta era sbagliata. Quello che i numeri sostengono
e' *"questo modello, a questo regime di ragionamento, dentro questo harness, non
supera la porta"*. La differenza non e' una cautela di forma: `gpt-5.6-sol` fa
1.00 con il ragionamento acceso, e nessuno dei quattro allestimenti sopra ce
l'aveva acceso allo stesso modo.

**Il confronto che regge sta dentro un allestimento solo**, fra le sue condizioni
di ingresso, ed e' esattamente quello che l'item chiedeva. `tabella_corse.py`
stampa lo stesso avviso a ogni esecuzione, cosi' chi legge i numeri lo trova
anche senza aprire questo file.

### Un numero inventato, trovato mentre scrivevo questa sezione

Per tre corse di `claude-opus-5` la tabella stampava sforzo **"alto"**, e il loro
`parametri.json` contiene `config: []`. Io non ho mai impostato nessun livello di
ragionamento per quel motore: "alto" era il valore predefinito di
`tabella_corse.py`, scritto per codex e applicato in silenzio a un motore che non
lo aveva. La colonna dichiarava una cosa misurata dove non c'era nessuna misura.

Adesso la colonna scrive **`ignoto`** quando nessuno ha impostato niente, e tiene
`alto` solo per codex, che quel predefinito lo documenta.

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

Il nome della porta viene dal criterio scritto prima e resta quello, ma quello
che la porta misura e' l'allestimento intero. Qui vuol dire: *`llama3.2` a
ragionamento nullo dentro `codex exec` non sa fare il compito.* Cosa sappia fare
lo stesso modello con il ragionamento acceso, questa prova non lo dice, perche'
il provider quel ragionamento lo rifiuta.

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

In questo allestimento il modello non sta giudicando: sta rispondendo quasi
sempre la stessa cosa, e prende i punti solo dove quella cosa capita di essere
giusta. Questa frase descrive `llama3.2` a ragionamento nullo dentro `codex
exec`, che e' l'unico modo in cui l'ho misurato.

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

**P2, sa il compito. Chiusa, ma il dato non lo boccia.** La porta chiedeva
accuratezza almeno 0.80 in almeno 2 corse su 3, e Qwen la raggiunge in **una
corsa sola**: la porta resta chiusa come regola operativa.

Sulle 30 risposte messe insieme pero' Qwen fa 21 giusti, e la fascia dei tassi
veri compatibili con quel dato va **da 0.52 a 0.84**. La soglia 0.80 ci sta
dentro. Quindi il verdetto onesto su questo motore e' **non determinato**, non
bocciato, e per deciderlo servirebbero dieci corse invece di tre.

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

## Dove si e' fermato il secondo tentativo, e chi ha deciso di ripartire

La mia regola di arresto mi fermava dopo due motori mancati, e chiedeva una
decisione di Niccolo' per un terzo. Niccolo' l'ha presa il 01/08/2026 e ha
chiesto di percorrere **tutte e due** le strade rimaste:

**Un modello locale piu' grande.** Io ho avviato lo scaricamento di
`qwen2.5-coder:14b`, che occupa circa 9 GB contro i 4,7 GB della variante da 7
miliardi.

**Il comando `claude`.** Niccolo' ha eseguito `claude auth login` e la riga di
comando adesso risponde. Io non potevo farlo al suo posto: quell'operazione
chiede le sue credenziali in un browser.

**Quello che non e' una strada, e resta tale:** abbassare la porta. Un confronto
fra famiglie fatto con un allestimento che sbaglia tre casi su dieci quando vede
tutto misurerebbe la debolezza dell'allestimento, e la scriverebbe come se fosse
una proprieta' del compito.

### Le tre corse di `qwen2.5-coder:14b`: il modello piu' grande va peggio

| corsa | risposte interpretabili | accuratezza |
|---|---|---|
| qwen14-forte-1 | 9 su 10 | 5/9 = 0.56 |
| qwen14-forte-2 | 8 su 10 | 6/8 = 0.75 |
| qwen14-forte-3 | 8 su 10 | 5/8 = 0.62 |

**P1 chiusa** per la prima volta: chiedeva 9 risposte su 10 in almeno 2 corse su
3, e le corse stanno a 9, 8 e 8. **P2 chiusa** come regola: nessuna corsa arriva
a 0.80.

Anche qui pero' il dato non boccia. Sulle 25 risposte interpretabili Qwen 14b ne
prende 16, e la fascia va **da 0.44 a 0.80**: tocca la soglia, quindi **non
determinato**. La porta che regge davvero su questo motore e' la P1, perche' le
risposte perse sono chiamate a strumenti e quello non e' rumore statistico.

**Il modello da 14 miliardi apre meno porte di quello da 7, e la ragione si legge
nelle risposte perse.** Non sono etichette storpiate come quelle di llama3.2:
sono **chiamate a strumenti**.

```
{"name": "get_goal", "arguments": {}}
{"name": "mcp__codex_apps__plugin_management", "arguments": {}}
```

Il modello piu' grande riconosce gli strumenti che `codex exec` gli presenta e
prova a usarli, invece di rispondere alla domanda. Il modello piu' piccolo quegli
strumenti li ignorava, e rispondeva.

**Questo dice qualcosa sull'harness e non sulla capacita' di giudizio.** Un
modello che chiede `get_goal` non ha sbagliato il caso: non ha ancora provato a
risolverlo. Contarlo come errore di giudizio sarebbe la stessa confusione che
questo documento sta correggendo.

## Terzo tentativo: il motore dichiarato prima delle corse

**Motore dichiarato: `claude-opus-5`**, famiglia Claude, raggiunto con la riga di
comando `claude` in modalita' `-p`. Io lo dichiaro qui prima di lanciare le
corse, come per i due precedenti.

**La porta resta quella scritta prima.** P1, P2 e P3 valgono identiche.

### Tre cose che vanno dette prima dei numeri, non dopo

**Primo, questo confronto mette a paragone due agenti e non due modelli nudi.**
Le corse di codex passano per `codex exec`, le corse locali passano anch'esse per
`codex exec`, ma le corse di Claude passano per `claude -p`, che porta con se' il
proprio prompt di sistema. Io ho misurato quanto pesa: **una chiamata consuma
circa 40.000 token di contesto di sistema per un prompt da poche centinaia.** Non
posso toglierlo, perche' la modalita' ridotta `--bare` pretende una chiave di
accesso che questa macchina non ha.

**Secondo, quel difetto non tocca la misura che conta.** La domanda dell'item non
e' "quale motore prende piu' punti", e' "il caso 06 sbaglia in condizione debole e
non in condizione forte anche fuori da `gpt-5.6-sol`?". Quel confronto avviene
**dentro** un solo motore, con lo stesso prompt di sistema in tutte e due le
condizioni, quindi l'harness e' costante e si cancella. Il difetto colpisce il
paragone fra le accuratezze assolute delle colonne, e quello va letto con la
riserva scritta qui sopra.

**Terzo, il modello che conduce questa prova e il modello sotto esame sono lo
stesso.** Io sono `claude-opus-5`, e chi legge ha diritto di trovarlo scritto
invece di scoprirlo. Il sottoprocesso pero' non eredita niente di questa
sessione: parte pulito, gira in una cartella vuota, ha gli strumenti disabilitati
e i server esterni esclusi, quindi non puo' aprire `gold.json` ne' questo file.
La contaminazione che `run_model.py` esiste per impedire riguarda cosa entra nel
prompt, e il prompt e' lo stesso file di testo che ha visto codex.

### Le tre corse di Opus: la porta si chiude sulla varianza

| corsa | risposte interpretabili | accuratezza | caso 06 |
|---|---|---|---|
| opus-forte-1 | 10 su 10 | 4/10 = **0.40** | giusto |
| opus-forte-2 | 10 su 10 | 9/10 = **0.90** | giusto |
| opus-forte-3 | 10 su 10 | 5/10 = **0.50** | sbagliato |

**P1 aperta, e la piu' larga di tutte le prove:** 30 risposte interpretabili su
30, nessuna etichetta inventata e nessuna chiamata a strumenti. **P3 aperta:**
caso 06 giusto in 2 corse su 3. **P2 chiusa:** una sola corsa raggiunge 0.80.

Qui la chiusura **regge anche sul dato** e non solo sulla regola: sulle 30
risposte Opus ne prende 18, la fascia va da 0.42 a 0.76, e sta **tutta sotto** la
soglia. E' l'unico dei due allestimenti a cavallo di stasera a cadere in modo
determinato, insieme a llama3.2.

**Quello che invece non si puo' dire e' che Opus sia andato peggio di Qwen 7b.**
Le due fasce sono 0.42-0.76 e 0.52-0.84, e si sovrappongono quasi per intero. I
due allestimenti falliscono in modi diversi, e quello si vede dalle etichette;
ma su **quanto** valgono, questi dati non li ordinano.

**Il numero che conta qui non e' la media, e' la distanza fra le corse.** Stessa
condizione, stessi dieci prompt, e il punteggio va da 0.40 a 0.90. Nessuna delle
altre prove di questo documento oscilla cosi': `gpt-5.6-sol` fa 1.00 sei volte su
sei nella stessa condizione. Una prova che oscilla di mezzo punto fra ripetizioni
non permette di attribuire niente a niente, ed e' per questo che la porta serve.

Opus ha inoltre la stessa sbilanciatura di llama3.2: **8 etichette
`introduced_by_diff` contro 22 `pre_existing`**, dove la gold su tre corse ne
vuole 18 e 12. Il caso 03 lo sbaglia in tutte e tre le corse.

### Una diagnosi che non e' una conclusione

Sul caso 05, che e' il piu' facile dei dieci, io ho misurato una cosa che vale la
pena scrivere e che **non e' stabilita**.

| cosa ho chiesto | risposta | quante volte |
|---|---|---|
| il prompt cosi' com'e', una parola sola | `pre_existing`, sbagliato | 3 su 3 |
| lo stesso, con il prompt di sistema sostituito | `pre_existing`, sbagliato | 3 su 3 |
| lo stesso, con `--effort high` | `pre_existing`, sbagliato | 3 su 3 |
| lo stesso **con lo spazio per spiegare** | `introduced_by_diff`, giusto | 1 su 1 |

Nell'ultima riga Opus ha scritto anche il ragionamento, e il ragionamento e'
corretto: nota che la base preservava l'ordine, che `list(set(...))` lo perde per
costruzione, e che il difetto vive nella riga sostituita.

**Ipotesi non verificata:** il vincolo "rispondi con una sola parola" impedisce
al modello il passaggio di ragionamento che gli darebbe la risposta giusta.

**Cosa la sostiene:** nove chiamate vincolate sbagliano, una libera indovina.
**Cosa la indebolisce:** `--effort high` non ha cambiato niente, e una sola
osservazione libera non e' una misura. **Cosa mancherebbe per stabilirla:** lo
stesso confronto su piu' casi e piu' ripetizioni, con la stessa leva applicata a
**tutti** i motori e non solo a Opus, altrimenti la leva diventa un vantaggio
regalato a uno solo.

Io non l'ho fatto in questa tornata, e il criterio spiega perche': *"nessun
ritocco al prompt per aiutare il secondo motore"*. Una leva del prompt uguale per
tutti sarebbe un esperimento nuovo con un criterio nuovo, non una riparazione di
questo.

## Il controllo che pareggia il confronto, dichiarato prima di eseguirlo

La leva del ragionamento e' il piu' grosso degli squilibri: `codex exec` gira a
sforzo alto, mentre **tutti e tre gli altri allestimenti girano a sforzo nullo**,
e non per una scelta mia. I modelli locali rifiutano i parametri di ragionamento,
e su `claude -p` la leva `--effort` non risponde.

### Che `--effort` non risponda e' misurato, non supposto

Sul caso 05 i livelli `low`, `high` e `max` producono la stessa risposta, gli
stessi **7 token di uscita**, le stesse letture di cache e circa 3,5 secondi.
Quel dato da solo non basterebbe, perche' potrebbe essere il compito a non
chiedere ragionamento, quindi ho aggiunto un controllo su un compito che il
ragionamento lo pretende, con lo stesso vincolo di formato: **la somma delle
cifre di 2 elevato alla 100**, che vale 115.

| livello | risposta | token di uscita | esito |
|---|---|---|---|
| `low` | 115 | 3 | **giusta** |
| `max` | 1115 | 4 | sbagliata |

Il livello massimo spende 4 token di uscita e sbaglia un calcolo che il livello
minimo azzecca. Nessun campo di `usage` o di `modelUsage` riporta token di
ragionamento. *Riserva:* non si puo' dimostrare l'assenza di un ragionamento
nascosto che non venga ne' fatturato ne' riportato, ma tre indizi puntano nella
stessa direzione.

### Il controllo, e cosa vorra' dire

Io non posso alzare gli altri fino a codex, quindi **abbasso codex fino a loro**:
tre corse in condizione forte con il ragionamento al minimo, dieci casi ciascuna.
Le due letture possibili, scritte adesso:

- **Codex resta a 1.00 o vicino.** Allora il ragionamento non e' quello che regge
  il suo punteggio, la porta chiusa dagli altri parla di loro, e lo squilibrio
  resta un difetto dichiarato ma non portante.
- **Codex scende.** Allora la soglia di 0.80 era tarata su un allestimento che
  aveva il ragionamento acceso, e gli altri sono stati giudicati contro un
  traguardo che era loro strutturalmente negato. In quel caso i verdetti delle
  porte **vanno riletti**, e questo file lo dira' in cima.

Nessuno dei due esiti riapre il confronto fra famiglie: quello resta chiuso.
Questo controllo dice **di che cosa parlano** i verdetti gia' scritti.

### L'esito: vale la prima lettura, e la porta regge

| corse | sforzo | accuratezza |
|---|---|---|
| `forte-1` … `forte-6` | alto | 1.00 in tutte e sei |
| `prova-none`, `codex-nessuno-1` … `-3` | **nessuno** | **1.00 in tutte e quattro** |

Quaranta risposte a ragionamento spento, **zero errori**, su tutti e dieci i
casi. Codex prende la condizione forte senza ragionare, esattamente come la
prende ragionando.

**Quindi la soglia della porta non chiedeva ragionamento**, e negarlo agli altri
tre allestimenti non gli ha negato il traguardo. Un allestimento che a
ragionamento spento fa 0.10, o 0.62, o oscilla fra 0.40 e 0.90, sta fallendo una
prova che a ragionamento spento si supera in pieno. **I verdetti delle porte
restano leggibili come sono scritti**, e lo squilibrio del ragionamento resta un
difetto dichiarato ma non portante.

**Quello che questo controllo non dice.** Non dice che il ragionamento sia
inutile in generale: `esito-scala.md` mostra che nella condizione **debole** i
casi 03 e 10 dipendono dallo sforzo, sbagliando 3 su 6 a ragionamento basso e 0
su 3 a ragionamento alto. Il ragionamento conta dove il compito e' duro, e la
condizione forte non lo e'. La porta pero' si misura proprio li', quindi il
controllo cade esattamente dove serviva.

**Una nota sul registro, perche' non sembri una corsa comparsa dal nulla.** La
corsa `prova-none` e' nata come collaudo del meccanismo, per vedere se codex
accettasse `model_reasoning_effort="none"`. Ha girato per intero sui dieci casi
con i parametri dichiarati, quindi **resta nel registro invece di essere
cancellata**. Nessuna corsa e' stata scartata in questa tornata.

## Cosa resta comunque acquisito, anche senza la tabella

**La seconda via esiste ed e' collaudata.** `run_model.py --motore oss` funziona,
i prompt restano identici, e il giorno che c'e' un motore ammissibile il
confronto costa tre comandi.

**La tabella non mescola piu' i motori.** `tabella_corse.py` ha adesso una
colonna `motore` e conta gli sbagli per caso **separatamente per ciascuno**.
Senza quella colonna, le dodici corse degli altri allestimenti avrebbero sommato
i loro errori a quelli di codex, e il caso 06 sarebbe passato da **9 sbagli a
14** senza che si vedesse perche'. Un lettore avrebbe trovato quel 14 fra un mese
e non avrebbe avuto modo di sapere che era sbagliato.

**La tabella dice adesso a che ragionamento e' girata ogni corsa, o ammette di
non saperlo.** Le corse di `claude-opus-5` portano `ignoto` e non piu' un `alto`
preso in prestito da codex, e ogni esecuzione stampa l'avviso che le accuratezze
di allestimenti diversi non si confrontano.

**Lo stesso difetto si e' ripresentato una scala piu' in basso, e l'ho preso.**
La prima versione della colonna stampava `oss`, cioe' il nome della **via di
accesso**, per tutti i modelli locali. Llama e Qwen passano tutti e due di li',
quindi la tabella li sommava fra loro esattamente come prima sommava le famiglie.
Adesso la colonna porta il nome del modello, e le tre righe di llama3.2 stanno
separate dalle tre di qwen2.5-coder.

**La porta ha funzionato.** E' la prima volta in questo lavoro che un criterio
scritto prima ferma le corse invece di autorizzarle, ed e' il caso in cui serve
davvero: quando i dati sembrerebbero confermare.

## Perche' questo tentativo si chiude qui, e cosa lo riaprirebbe

Niccolo' ha deciso il 01/08/2026 di chiudere il confronto fra famiglie invece di
inseguirlo, e la ragione sta nei dati sopra: **il blocco non e' la mancanza di un
motore capace, e' che ogni via disponibile passa per un harness da agente, e
l'harness ha dominato la misura tutte e quattro le volte.**

I quattro allestimenti falliscono in quattro modi diversi, e nessuno dei quattro
somiglia a "questo modello non capisce i diff":

| allestimento | come fallisce |
|---|---|
| `llama3.2` | risponde quasi sempre la stessa etichetta |
| `qwen2.5-coder:7b` | sfiora la soglia e non la tiene |
| `qwen2.5-coder:14b` | emette **chiamate a strumenti** invece dell'etichetta |
| `claude-opus-5` | oscilla di mezzo punto fra ripetizioni identiche |

**Il segnale che chiude la strada e' il terzo.** Il modello locale piu' grande va
**peggio** di quello piu' piccolo, e va peggio perche' riconosce gli strumenti che
`codex exec` gli mette davanti e prova a usarli. In una prova di capacita' il
modello piu' grande dovrebbe andare meglio. Qui la variabile che comanda non e'
la capacita', e' quanto l'agente si mette in mezzo. Comprare un modello locale
ancora piu' grande andrebbe con ragionevole probabilita' nella stessa direzione,
quindi non si compra.

**Cosa servirebbe davvero: una chiamata nuda al modello**, senza agente attorno.
Su questa macchina non esiste. `claude --bare` la fornisce ma pretende una chiave
di accesso a pagamento, e l'abbonamento in uso non ne ha una. Chi arriva qui con
una chiave riapre l'item in mezz'ora, perche' tutto il resto e' costruito: le
fixture, la gold derivata eseguendo, il criterio, le tre vie di `run_model.py` e
la tabella che tiene separati gli allestimenti.

**Cosa questo tentativo lascia, che non c'era ieri.** La macchina per interrogare
un secondo motore, verificata. La prova che lo squilibrio del ragionamento non
regge il risultato, misurata invece che supposta. E un difetto di metodo che
prima non era visibile: **questa eval, cosi' com'e', misura allestimenti e non
modelli**, e chiunque la citi deve dire quale allestimento.

Il limite dichiarato in fondo a `esito-scala.md` resta quindi **aperto e
documentato**, che e' una posizione diversa dall'essere aperto e basta.
