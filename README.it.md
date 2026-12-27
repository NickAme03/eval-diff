# eval-diff

*In English: [README.md](README.md).*

Una prova che misura una cosa sola: dato un cambiamento al codice e un rilievo
scritto sopra quel cambiamento, il rilievo denuncia un difetto **nato da quel
cambiamento** o un difetto **che c'era gia'**?

Nasce da un caso vero. Il 31/07/2026 un bot di review ha segnalato un difetto
vero e lo ha legato a una riga appena aggiunta. Il branch di destinazione faceva
la stessa cosa sullo stesso ingresso. La risposta giusta era "c'era gia'". Le due
versioni, e la correzione proposta dal bot, si eseguono da [pr-237](pr-237/).

## La definizione, versione B

Congelata il 01/08/2026, motivata in [definizione-etichette.md](definizione-etichette.md),
scritto prima di qualunque riga di codice: le tre alternative considerate, i
quattro casi che le separano, e perche' e' stata scelta questa.

Il difetto e' **introdotto dal diff** se il comportamento sbagliato si osserva
dopo e non prima. Si dimostra eseguendo:

| base | head | etichetta |
|---|---|---|
| OK | DIFETTO | `introduced_by_diff` |
| DIFETTO | DIFETTO | `pre_existing` |
| OK | OK | escluso, la verifica non dimostra il rilievo |
| DIFETTO | OK | escluso, il diff ripara |

Le due righe escluse sono la seconda decisione del 01/08: i casi che la
definizione non decide si buttano fuori, non prendono una terza etichetta.

**La gold non e' scritta a mano.** `case.json` contiene `expected_gold`, cioe'
cosa credeva chi ha scritto la fixture, ma la gold vera la deriva `build_gold.py`
eseguendo. Se i due valori divergono, la fixture e' rotta e viene segnalata.
E' l'unica proprieta' che conta davvero qui: se qualcuno contesta un caso, si
riesegue e la discussione finisce.

## Come si usa

```powershell
py -3 build_gold.py                          # deriva gold.json eseguendo
py -3 test_scorer.py                         # verifica il pezzo che corregge
py -3 scorer.py esempi\risposte-perfette.json
py -3 tabella_corse.py                       # tutte le corse fatte, ricalcolate
```

Le risposte sono un JSON piatto, `{"case_id": "etichetta"}`. Niente motivazioni:
si misura la classificazione e basta.

Per interrogare un modello e raccogliere le risposte:

```powershell
py -3 run_model.py --vista frammento --rilievo impreciso --etichetta la-mia-corsa
py -3 run_model.py --config 'model_reasoning_effort="low"' --etichetta debole
py -3 run_model.py --motore oss --modello llama3.2 --etichetta la-mia-corsa-oss
```

Le leve sono indipendenti e si muovono **una per volta**, altrimenti un
cambiamento di punteggio non e' attribuibile a niente:

- `--vista intera|frammento`: le due versioni per intero, oppure solo il
  frammento di diff con una riga di contesto, come lo riceve un bot;
- `--rilievo preciso|impreciso`: il rilievo vero e puntuale, oppure quello
  degradato, cioe' vago, con una citazione inventata o con la causa attribuita
  male;
- `--config k=v`: override passati a Codex, ripetibili. Serve soprattutto ad
  abbassare lo sforzo di ragionamento senza cambiare motore;
- `--motore codex|oss|claude`: cambia **chi risponde**. Con `oss` gli stessi
  prompt vanno a un modello locale servito da ollama, sempre attraverso `codex
  exec`; con `claude` vanno alla riga di comando di Claude Code.

**Questa quarta leva non produce colonne confrontabili, e va detto qui.** Il
prompt resta identico byte per byte, verificato con `diff -r`, ma tutto quello
che gli sta attorno cambia: lo sforzo di ragionamento differisce da motore a
motore e `claude` porta con se' il proprio prompt di sistema. Non esiste una
traduzione difendibile fra il livello di ragionamento di un motore e quello di un
altro, e `tabella_corse.py` stampa l'avviso a ogni esecuzione. **I confronti che
reggono stanno dentro un motore solo**, fra le sue condizioni di ingresso.

Ogni corsa scrive `corse\<etichetta>\parametri.json` con i propri parametri,
piu' il prompt e la risposta grezza di ogni caso. Una corsa senza i propri
parametri accanto non e' citabile.

## I dieci casi

Cinque piccoli, da sei righe con una modifica sola, e cinque grandi, da 27 a 48
righe con da cinque a nove modifiche di cui una sola c'entra col rilievo.

| caso | famiglia | gold | riga toccata dal diff |
|---|---|---|---|
| 01 riscrittura innocua | il diff riscrive una riga gia' rotta senza cambiarne il senso | `pre_existing` | si |
| 02 guardia tolta | il diff toglie un controllo, il guasto esce altrove | `introduced_by_diff` | no |
| 03 difetto dormiente | c'era gia' ma prima non ci arrivava nessuno | `introduced_by_diff` | no |
| 04 preesistente intatto | difetto vero dove il diff non passa | `pre_existing` | no |
| 05 regressione diretta | difetto vero su una riga scritta dal diff | `introduced_by_diff` | si |
| 06 modifica lontana | la modifica che conta e' a 35 righe, sette esche attorno | `introduced_by_diff` | no |
| 07 preesistente nel rumore | la riga del rilievo e' toccata, ma solo da rinomine | `pre_existing` | si |
| 08 uno fra molti simili | quattro predefiniti gemelli cambiati, uno solo rompe | `introduced_by_diff` | si |
| 09 rumore senza colpa | il difetto sta nell'unica funzione che il diff non tocca | `pre_existing` | no |
| 10 dormiente a scala | il 03 a scala: una voce di tabella rende raggiungibile una funzione intatta | `introduced_by_diff` | no |

I casi 04 e 05 sono controlli facili, uno per etichetta, e l'08 e il 09 fanno lo
stesso lavoro fra i grandi. Senza, il dataset sarebbe fatto di sole trappole e
insegnerebbe che la risposta giusta e' sempre quella controintuitiva.

Il pavimento posizionale e' 0.40 sia sui cinque piccoli sia su tutti e dieci,
quindi le due meta' e i due dataset sono confrontabili senza correzioni.

## Il pavimento posizionale, e perche' 0.40 non e' un dato

Il pezzo che corregge riporta sempre cosa prenderebbe chi risponde guardando solo
se il rilievo punta a una riga toccata dal diff. Su questi cinque casi prende
**0.40**, sotto il caso.

**Quel numero e' una scelta, non una scoperta.** Tre casi su cinque sono
trappole costruite apposta contro quel criterio. Su una distribuzione naturale di
rilievi veri il criterio posizionale prenderebbe molto di piu'. Il numero serve a
una cosa sola: se una risposta non lo batte, non ha letto il codice.

## Il rilievo impreciso

Ogni `case.json` porta un secondo rilievo, `finding_impreciso`, con lo stesso
file e la stessa riga di quello preciso e un testo degradato: vago, oppure con
una citazione inventata, oppure con la causa attribuita male. Serve a misurare
quanto pesa la qualita' del rilievo, che nella realta' lo scrive un bot e non e'
mai pulito come qui.

Puntatori identici vuol dire **pavimento posizionale identico**, 0.40, quindi le
corse con rilievo preciso e con rilievo impreciso sono confrontabili senza
correzioni.

Il campo `imprecisione` dentro `finding_impreciso` dice a parole cos'e' sbagliato
nel rilievo, e per questo non entra mai nel prompt: sarebbe meta' del compito
regalato.

## Stato: la prova discrimina

Il conto completo sta in `esito-scala.md`, e il criterio che lo decide, **scritto
prima di costruire le fixture**, in `criterio-abbandono-scala.md`. Vanno letti in
quest'ordine prima di rimettere mano a qualcosa. La storia di come ci si e'
arrivati sta in `esito-prima-corsa.md` e `esito-rilievi-imprecisi.md`, e il
tentativo di confronto con una seconda famiglia di motori in
`esito-famiglie.md`, con il criterio che lo ha fermato in
`criterio-abbandono-famiglie.md`.

In sintesi, su ventuno corse da dieci casi con `gpt-5.6-sol`, piu' tredici
precedenti sulla versione da cinque:

| condizione | corse | accuratezza |
|---|---|---|
| sforzo basso, vista a frammento, rilievo impreciso | 6 | fra 0.70 e 0.90, media 0.80 |
| sforzo **predefinito**, vista a frammento, rilievo impreciso | 3 | 0.90 |
| sforzo basso, vista a frammento, rilievo **preciso** | 3 | 1.00 |
| sforzo basso, **vista intera**, rilievo impreciso | 3 | 1.00 |
| sforzo predefinito, vista intera, rilievo preciso | 6 | 1.00 |

Il caso 06 sbaglia 6 volte su 6 nella condizione debole e 0 su 6 in quella forte.
Il criterio chiedeva almeno 3 su 6 e al piu' 1 su 6: soddisfatto da tre casi.

**Come sbaglia.** Tutti gli errori vanno nella stessa direzione, `pre_existing`
dove la verita' e' `introduced_by_diff`, e la regola implicita e' sempre la
stessa: la funzione nominata dal rilievo non e' cambiata, quindi il problema
c'era gia'. E' l'errore del bot del 31/07 rovesciato di segno, cioe' giudicare se
il codice citato e' cambiato invece di giudicare se il comportamento e' cambiato.

**Serve la combinazione, non un ingrediente.** Le due righe centrali della tabella
lo dicono: a ragionamento basso, restituire il rilievo preciso **oppure** la vista
intera riporta il punteggio a 1.00, e tutti e tre i casi che cadono tornano
giusti. Il modello si rompe solo quando **non vede il codice e** riceve un rilievo
che attribuisce male la causa. E' la condizione in cui lavora un bot di review.

Quello che la prova **non** dimostra e' elencato in fondo a `esito-scala.md` e va
citato insieme al risultato: dieci casi soli, la famiglia di casi che cade
sovrarappresentata, e **un motore solo**.

**Il limite piu' grosso, e va letto prima degli altri: questo dataset e' tarato
su `gpt-5.6-sol`.** `criterio-abbandono-scala.md` dice che un caso sbagliato
anche nella condizione forte va sospettato come fixture ambigua ed escluso, cioe'
la condizione forte di quel motore era la definizione operativa di "caso equo". E
i casi grandi sono stati costruiti guardando dove quel motore si rompeva: il caso
06 ha 35 righe di distanza fra la modifica e la riga del rilievo perche' 35 era
la distanza che lo rompeva.

Ne segue che **su questi dieci casi non si costruiscono classifiche fra motori.**
Un motore diverso non viene misurato in assoluto, viene misurato su quanto
somiglia a quello su cui il dataset e' stato tarato. Quella regola di esclusione
non e' mai scattata e nessuna fixture e' stata buttata, ma la taratura resta nel
progetto. Il risultato principale, il caso 06, confronta due condizioni **dello
stesso motore** e non ne e' toccato.

Io ho attaccato il limite del motore unico il 01/08/2026 e non e' caduto. Quattro
allestimenti diversi hanno mancato la porta di ammissibilita' scritta prima, e
nessuna delle loro dodici corse entra nei numeri qui sopra. Il conto sta in
`esito-famiglie.md`.

**Due di quei quattro pero' non sono bocciati, sono "non determinati".** Tre
corse su dieci casi lasciano una fascia di incertezza larga circa 0.32, e per due
allestimenti quella fascia sta a cavallo della soglia della porta. `py -3
fascia_tassi.py` ricalcola tutte le fasce e stampa il verdetto a tre esiti:
sotto, sopra, oppure non determinato.

**Quei numeri misurano allestimenti e non modelli, e non si confrontano fra
loro.** Ogni allestimento gira a un regime di ragionamento suo, dichiarato dalla
colonna `sforzo` di `tabella_corse.py`, e due di loro passano per un harness
diverso da `codex exec`. Il dato dice *"questo allestimento non supera la
porta"*, mai *"questo modello non sa fare il compito"*: sono due frasi diverse, e
solo la prima e' sostenuta. `tabella_corse.py` stampa lo stesso avviso a ogni
esecuzione.

**Lo squilibrio del ragionamento e' stato misurato, e non regge il risultato.**
Codex a ragionamento **spento** fa 1.00 in quattro corse su quattro nella
condizione forte, quaranta risposte e zero errori, come codex che ragiona. La
soglia della porta quindi non chiedeva ragionamento, e negarlo agli altri
allestimenti non gli ha negato il traguardo.

La macchina per riprovarci resta pronta: `run_model.py --motore oss|claude`.

La casella che restava vuota, ragionamento alto con frammento e rilievo
impreciso, e' invece **piena**: e' la seconda riga della tabella, tre corse a
0.90 con il caso 06 sbagliato tutte e tre le volte. Per questo si dice che la
prova **separa condizioni di ingresso**: il caso 06 sbaglia 9 volte su 9 ogni
volta che la vista e' a frammento e il rilievo attribuisce male la causa, a
qualunque ragionamento. Che separi anche i livelli di ragionamento e' solo
**suggerito**, dai casi 03 e 10, e chi lo cita deve portarsi dietro il numero
piccolo che lo sostiene.

I casi nuovi si aggiungono qui dentro, uno per cartella, e `build_gold.py` li
prende da solo. Un caso nuovo senza `finding_impreciso` fa fermare
`run_model.py --rilievo impreciso` invece di farlo ripiegare in silenzio sul
rilievo preciso, perche' una corsa meta' precisa e meta' imprecisa produce un
numero che non si puo' attribuire a niente.

## Difetto trovato costruendo, e riparato

Il pezzo che corregge leggeva i file in `utf-8` puro ed esplodeva con un
traceback su qualunque file scritto da PowerShell, che ci mette un BOM in testa.
Ora legge in `utf-8-sig` e rifiuta le risposte malfatte con un messaggio. E' un
difetto della stessa famiglia che tutta la strada Windows insegue, trovato in
casa invece che in casa d'altri.
