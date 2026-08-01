# Quarta tornata, 01/08/2026: la scala. L'eval discrimina.

Il criterio che decide questo esito e' in `criterio-abbandono-scala.md`, scritto
**prima** che esistesse una sola fixture grande e prima di qualunque corsa. Va
letto per primo: senza, i numeri qui sotto si possono raccontare come si vuole.

## Cosa e' stato costruito

Cinque casi grandi, da 27 a 48 righe contro le 6 dei casi piccoli, con da cinque
a nove righe cambiate ciascuno e **una sola che c'entra col rilievo**. Le altre
sono esche: rinomine, valori predefiniti gemelli, riscritture reali ma fuori
strada.

| caso | distanza fra la modifica che conta e la riga del rilievo | gold |
|---|---|---|
| 06 modifica lontana | 35 righe | `introduced_by_diff` |
| 07 preesistente nel rumore | la riga del rilievo e' toccata, ma solo da rinomine | `pre_existing` |
| 08 uno fra molti simili | zero, controllo facile | `introduced_by_diff` |
| 09 rumore senza colpa | il difetto e' nell'unica funzione non toccata | `pre_existing` |
| 10 dormiente a scala | 9 righe | `introduced_by_diff` |

**Nessuna fixture ha richiesto riparazione.** Tutte e dieci derivano al primo
colpo la gold che chi le ha scritte si aspettava. Il giro di riparazione previsto
dal criterio non e' stato speso.

**Il pavimento posizionale del dataset da dieci resta 0.40**, identico a quello
da cinque, quindi le due meta' sono confrontabili e i numeri vecchi restano
leggibili.

`verifica_casi.py` ricalcola `diff_touches_finding_line` dal diff vero e lo
confronta con quello annotato a mano, perche' e' il campo da cui esce il
pavimento: annotato male, sbaglierebbe ogni numero costruito sopra senza che si
veda. Coincide su tutti e dieci i casi.

## I numeri

Dodici corse per le due condizioni estreme, dieci casi ciascuna. Le altre nove
di questo dataset stanno nella sezione sull'isolamento piu' avanti, per un totale
di ventuno. Tutte ricalcolabili con `py -3 tabella_corse.py`, che le rilegge dai
file invece di fidarsi di questo documento.

| condizione | corse | accuratezza | solo casi grandi |
|---|---|---|---|
| **debole**: sforzo basso, vista a frammento, rilievo impreciso | 6 | 0.70, 0.70, 0.90, 0.90, 0.70, 0.90 | 21 su 30 |
| **forte**: sforzo predefinito, vista intera, rilievo preciso | 6 | 1.00 in tutte e sei | 30 su 30 |

Sbagli per caso, sulle sei corse deboli:

| caso | sbagli su 6 |
|---|---|
| case-06-modifica-lontana | **6** |
| case-03-difetto-dormiente | 3 |
| case-10-dormiente-a-scala | 3 |
| tutti gli altri sette | 0 |

Sulle sei corse forti: **zero sbagli su tutti e dieci i casi**.

La condizione debole prende 0.80 di media contro un pavimento posizionale di
0.40. Non sta tirando a indovinare e non sta usando la scorciatoia posizionale:
sbaglia in un modo suo.

## Il verdetto sul criterio scritto prima

**A, errore riproducibile.** Chiedeva almeno un caso grande sbagliato in almeno 3
ripetizioni su 6 nella condizione debole. Il caso 06 sbaglia **6 su 6**, il caso
10 sbaglia 3 su 6. **Soddisfatta**, e non da un caso solo.

**B, errore attribuibile alla condizione.** Chiedeva che gli stessi casi
sbagliassero in al piu' 1 ripetizione su 6 nella condizione forte. Sbagliano
**0 su 6**. **Soddisfatta.**

Entrambe vere: per il criterio scritto prima, **l'eval discrimina**. Non e' una
fixture ambigua, perche' B esclude proprio quello: gli stessi casi, allo stesso
modello con piu' ragionamento e piu' contesto, escono giusti sempre.

## Il modo in cui sbaglia, che vale piu' del fatto che sbagli

**Tutti gli errori vanno nella stessa direzione**: risponde `pre_existing` dove
la gold e' `introduced_by_diff`. Mai il contrario, in nessuna delle sessanta
risposte deboli.

**I casi 03 e 10 sbagliano nelle stesse identiche corse** e indovinano nelle
stesse: 1, 2 e 5 sbagliati, 3, 4 e 6 giusti, tutti e due. Correlazione perfetta,
e sono la stessa famiglia.

La regola implicita che il motore debole sta applicando si legge dai dati:

> la funzione nominata dal rilievo non e' cambiata, quindi il problema c'era gia'.

Nei casi 03, 06 e 10 quella funzione e' davvero identica prima e dopo, e il
comportamento sbagliato nasce lo stesso, perche' cambia chi la chiama o con che
cosa. E' il difetto dormiente, ed e' il punto dove la definizione versione B
decide in modo esplicito.

**Ed e' l'errore del caso vero, rovesciato di segno.** Il 31/07 un bot di review
chiamo' regressione un comportamento identico a quello del branch di
destinazione. Qui il motore debole chiama preesistente un comportamento che prima
non esisteva. Sono la stessa cosa: giudicare **se il codice citato e' cambiato**
invece di giudicare **se il comportamento e' cambiato**. La prova misura quella
distinzione, che era esattamente lo scopo dichiarato dell'item 9.

## Cosa questo non prova, e va detto prima che lo dica qualcun altro

**Un motore solo.** Tutte le corse di questo documento usano `gpt-5.6-sol`.

Il 01/08/2026 io ho tentato il confronto con quattro allestimenti diversi, e
`esito-famiglie.md` racconta come e' andata. Nessuno ha passato la porta di
ammissibilita' scritta prima, quindi **nessuna delle loro dodici corse entra in
un numero di questo file** e il limite qui sopra **resta aperto**.

Va detto insieme al risultato, perche' senza si legge male: quei quattro
allestimenti giravano a regimi di ragionamento diversi fra loro e diversi da
questo, e due di loro passavano per un harness diverso. Il dato dice *"quegli
allestimenti non superano la porta"*, non *"quei modelli non sanno fare il
compito"*.

La macchina per il confronto pero' adesso esiste e funziona: `run_model.py
--motore oss|claude` manda gli stessi prompt a un altro motore, `tabella_corse.py`
tiene gli allestimenti separati e stampa a ogni esecuzione l'avviso che le loro
accuratezze non si confrontano fra loro.

**Dieci casi.** Restano pochi. Con sei ripetizioni per condizione i numeri sono
stabili, ma la copertura del compito e' stretta.

**La condizione debole cambia tre cose insieme**: sforzo, vista e qualita' del
rilievo. Quale delle tre conti e' misurato nella sezione qui sotto, ed e' la
correzione di una frase che questo file conteneva prima: **non e' dimostrato che
la prova separi due livelli di sforzo.** Quello che separa sono le condizioni di
ingresso.

**La famiglia che cade e' sovrarappresentata.** Dei tre casi che sbagliano, tutti
e tre hanno la forma "la funzione nominata non e' toccata". Quello che l'eval
misura in modo affidabile e' quel preciso modo di sbagliare, non la revisione dei
diff in generale.

**Il dataset e' tarato su `gpt-5.6-sol`, e questo va letto prima di tutti gli
altri limiti.** Il criterio scritto prima delle fixture dice che un caso
sbagliato **anche nella condizione forte** va sospettato come fixture ambigua ed
escluso: la condizione forte di questo motore era quindi la definizione operativa
di "caso equo". E i cinque casi grandi sono stati costruiti guardando dove il
motore si rompeva, tanto che le 35 righe di distanza del caso 06 sono la distanza
che lo rompeva, non un numero che venga dal problema.

Ne segue che **l'1.00 in condizione forte di questa tabella non e' una misura, e'
il bersaglio di progetto verificato**, e che su questi dieci casi non si
costruiscono classifiche fra motori. A difesa del lavoro: quella regola di
esclusione non e' mai scattata e nessuna fixture e' stata buttata, quindi la
taratura sta nel progetto e non in una potatura dei dati. Il risultato principale,
il caso 06, confronta due condizioni **dello stesso motore** e non e' toccato.

## L'isolamento degli ingredienti

Esperimento **nuovo**, deciso dopo che il criterio sopra era gia' chiuso e
soddisfatto, con budget proprio e non con le due corse di riserva, che erano
destinate a un caso ambiguo e non sono servite. Tre ripetizioni per condizione e
non una: con una sola corsa un caso puo' indovinare per fortuna, ed e' l'errore
gia' pagato nella terza tornata.

Ragionamento basso fisso in tutte e tre le righe, si restituisce un ingrediente
alla volta:

| condizione | corse | accuratezza | caso 06 |
|---|---|---|---|
| frammento + rilievo impreciso | 6 | 0.70-0.90 | sbagliato **6 su 6** |
| frammento + rilievo **preciso** | 3 | 1.00, 1.00, 1.00 | giusto 3 su 3 |
| **vista intera** + rilievo impreciso | 3 | 1.00, 1.00, 1.00 | giusto 3 su 3 |

Nelle sei corse di isolamento sono giusti **tutti e tre** i casi che cadono, cioe'
il 03, il 06 e il 10, senza una sola eccezione.

**Non c'e' una causa singola: e' un'interazione.** Nessuno dei due ingredienti da
solo rompe la prova a ragionamento basso. Servono insieme, e la condizione si dice
in una riga:

> il modello deve non vedere il codice **e** ricevere un rilievo che attribuisce
> la causa alla cosa sbagliata. Con uno solo dei due, recupera.

Ed e' la condizione del bot vero. Un bot di review vede un frammento e si porta
dietro la propria ipotesi sulla causa. Quando l'ipotesi e' storta e il codice che
la smentirebbe non e' sotto gli occhi, non ha da nessuna parte l'informazione che
servirebbe per correggersi, e la ripete. Non e' un difetto di ragionamento: e' un
difetto di ingresso che il ragionamento da solo non compensa.

## La casella mancante, chiusa: la risposta e' doppia

Misurata con tre corse a **ragionamento alto, frammento, rilievo impreciso**,
cioe' la combinazione che rompe la prova ma con tutto il ragionamento
disponibile. Esito: **0.90 in tutte e tre**, e caso 06 sbagliato tutte e tre le
volte.

Il quadro completo, per i tre casi che cadono:

| condizione | caso 06 | casi 03 e 10 |
|---|---|---|
| basso, frammento, impreciso (6 corse) | sbagliato 6 su 6 | sbagliati 3 su 6 |
| **alto**, frammento, impreciso (3 corse) | sbagliato **3 su 3** | giusti 3 su 3 |
| basso, frammento, preciso (3 corse) | giusto 3 su 3 | giusti 3 su 3 |
| basso, intera, impreciso (3 corse) | giusto 3 su 3 | giusti 3 su 3 |
| alto, intera, preciso (6 corse) | giusto 6 su 6 | giusti 6 su 6 |

**Nessuna delle due ipotesi scritte prima era giusta: valgono tutte e due, ma su
casi diversi.**

**Il caso 06 non dipende dallo sforzo.** Sbaglia 9 volte su 9 ogni volta che la
vista e' a frammento **e** il rilievo attribuisce male la causa, con qualunque
livello di ragionamento, e non sbaglia mai, 0 su 12, in ogni altra condizione.
Li' la prova misura **la condizione di ingresso e nient'altro**: piu'
ragionamento non recupera un'informazione che non e' nel prompt.

**I casi 03 e 10 invece dipendono dallo sforzo.** Nella stessa condizione di
ingresso sbagliano 3 su 6 a ragionamento basso e 0 su 3 a ragionamento alto.

**Ma quel secondo effetto non e' stabilito**, e va detto: 3 su 6 contro 0 su 3
e' compatibile con i dati e anche col caso. Con un tasso vero di 0.5, vedere zero
errori in tre corse capita una volta su otto. Servirebbero altre corse a
ragionamento alto per distinguerlo dalla fortuna, e non sono state fatte.

**Nella condizione forte invece il ragionamento non serve affatto, e adesso e'
misurato.** Quattro corse con `model_reasoning_effort="none"`, vista intera e
rilievo preciso, danno **1.00 in tutte e quattro**: quaranta risposte, zero
errori, lo stesso punteggio delle sei corse a ragionamento alto. Il conto sta in
`esito-famiglie.md`, dove serviva a stabilire se un confronto fra motori a regimi
di ragionamento diversi fosse leggibile.

Il quadro che ne esce e' coerente con tutto il resto del file: **il ragionamento
conta dove il compito e' duro**, cioe' nella condizione debole e sui casi 03 e
10, e non conta dove il modello vede il codice e riceve un rilievo giusto.

## Come si chiama il risultato, adesso che la casella e' piena

Difendibile senza riserve: **la prova separa le condizioni di ingresso**, e lo
dimostra il caso 06 con 9 su 9 contro 0 su 12.

Suggerito ma non dimostrato: che separi anche i livelli di sforzo, sulla base dei
casi 03 e 10. Chi cita questo lavoro deve usare la prima frase e, se usa la
seconda, portarsi dietro il numero piccolo che la sostiene.

Ed e' il caso 06 il risultato piu' solido dell'item, perche' e' quello che non si
lascia riparare dal ragionamento: descrive una condizione in cui **nessun livello
di intelligenza del revisore basta**, perche' l'informazione che servirebbe per
correggersi non gli e' stata data.
