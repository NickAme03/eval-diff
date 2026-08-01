# Quinta tornata, 01/08/2026: il confronto fra famiglie. La porta non si e' aperta.

Il criterio che decide questo esito e' in `criterio-abbandono-famiglie.md`,
scritto **prima** di sapere se il secondo motore fosse capace del compito. Va
letto per primo, come sempre.

**Esito in una riga: il confronto e' nullo, e il limite dichiarato da
`esito-scala.md` resta aperto.** Non c'e' una tabella a due famiglie, e non
perche' i numeri fossero brutti: perche' il motore provato non ha passato la
porta di ammissibilita', e il criterio dice che sotto quella porta non si misura
niente.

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

## Cosa resta aperto, e cosa servirebbe per chiuderlo

Il limite di `esito-scala.md` **resta**, con una riga in piu': non e' stato
provato con successo su un'altra famiglia, ed e' stato provato con `llama3.2`,
che non e' risultato ammissibile.

Serve un motore locale piu' capace, cioe' uno che passi le tre porte. La spesa
non e' in corse, e' uno scaricamento da qualche gigabyte. **Non e' stato fatto:
scaricare un modello nuovo e' una decisione di Niccolo', non mia.** I candidati
sensati, tutti di famiglie diverse fra loro e da Llama, sono un modello Qwen
specializzato sul codice, oppure un Gemma.

Quello che invece **non** e' un candidato: chiedere a un motore che ha gia'
letto questo repository. Un modello che ha visto `gold.json`, o anche solo questo
file, sa dove sono le risposte, e la prima riga di `run_model.py` esiste per
impedire esattamente quello.

## Cosa resta comunque acquisito, anche senza la tabella

**La seconda via esiste ed e' collaudata.** `run_model.py --motore oss` funziona,
i prompt restano identici, e il giorno che c'e' un motore ammissibile il
confronto costa tre comandi.

**La tabella non mescola piu' due famiglie.** `tabella_corse.py` ha adesso una
colonna `motore` e conta gli sbagli per caso **separatamente per famiglia**.
Senza, le tre corse di llama3.2 avrebbero sommato i loro errori a quelli di
codex, e il caso 06 sarebbe passato da 9 sbagli a 11 senza che si vedesse
perche'. E' il difetto che si sarebbe notato fra un mese, leggendo un numero
sbagliato senza sapere che lo era.

**La porta ha funzionato.** E' la prima volta in questo lavoro che un criterio
scritto prima ferma le corse invece di autorizzarle, ed e' il caso in cui serve
davvero: quando i dati sembrerebbero confermare.
