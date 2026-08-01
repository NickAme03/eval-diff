# Criterio di abbandono del confronto fra famiglie, scritto prima delle corse

Scritto il 01/08/2026, **prima** di qualunque corsa su un motore diverso da
`gpt-5.6-sol` e prima di sapere se quel motore sia capace del compito. Serve alla
stessa cosa di sempre: impedire che i numeri arrivino prima della regola che
decide cosa significano.

`criterio-abbandono-scala.md` **non si riusa**, e va detto perche'. Quello era
tarato su un confronto fra livelli di sforzo dentro una sola famiglia, e chiedeva
che lo stesso caso sbagliasse in una condizione e non nell'altra. Qui la domanda
e' diversa: non "questa prova separa due condizioni", che e' gia' stabilito, ma
**"quello che la prova ha misurato e' una proprieta' del compito o una proprieta'
di `gpt-5.6-sol`?"**

## La leva che si tiene ferma e quella che non esiste

`esito-scala.md` dice che la condizione debole cambia tre cose insieme, sforzo,
vista e qualita' del rilievo, e che quelle dimostrate sono le ultime due. Il
confronto fra famiglie eredita quella correzione:

**Lo sforzo di ragionamento non entra nel confronto.** Non e' una scelta di
comodo, e' che non esiste una traduzione difendibile fra il livello di sforzo di
una famiglia e quello di un'altra. Un secondo motore gira al proprio
ragionamento predefinito, e questo va scritto accanto a ogni numero.

**Le condizioni di ingresso si tengono identiche**, perche' quelle vivono nel
prompt e non nel motore:

- **debole:** `--vista frammento --rilievo impreciso`
- **forte:** `--vista intera --rilievo preciso`

Il prompt e' costruito dallo stesso `run_model.py` e salvato su disco accanto
alla risposta, quindi chi contesta apre il file invece di fidarsi di questa riga.

## La porta di ammissibilita', che si attraversa prima di misurare qualsiasi cosa

Un motore che non sa fare il compito **non puo' dire niente** sulle condizioni di
ingresso: i suoi errori parlano della sua capacita', non dell'ingresso. Prima di
contare qualunque cosa nella condizione debole, il secondo motore deve passare
tutte e tre queste porte nella condizione **forte**, misurate su tre corse:

**P1, sa rispondere.** Almeno 9 casi su 10 producono una risposta interpretabile,
in almeno 2 corse su 3. `estrai_etichetta` non indovina: una risposta che
contiene entrambe le parole o nessuna e' un buco dichiarato, e un motore che ne
produce piu' di uno per corsa non sta rispondendo alla domanda.

**P2, sa il compito.** Accuratezza di almeno **0.80** in almeno 2 corse su 3. Il
pavimento posizionale del dataset e' 0.40: 0.80 e' il doppio del pavimento, ed e'
sotto l'1.00 che fa `gpt-5.6-sol`, cosi' la porta non chiede di essere bravo
quanto lui, chiede di non tirare a indovinare.

**P3, prende il caso che conta.** Il caso 06 giusto in almeno 2 corse su 3 nella
condizione forte. Senza questo, un caso 06 sbagliato nella condizione debole non
si puo' attribuire alla condizione, perche' quel motore lo sbaglia e basta.

**Se una qualunque delle tre porte non si apre, il confronto e' nullo.** Non si
procede alle corse deboli, non si pubblica una tabella a due famiglie, e si
scrive che il limite dichiarato da `esito-scala.md` **resta aperto**, con il
nome del motore provato e la porta che ha mancato. Un confronto nullo dichiarato
vale; un confronto nullo raccontato come parziale conferma non vale niente.

## La trappola da nominare adesso, perche' dopo somiglia a un risultato

Il caso 06 ha gold `introduced_by_diff`. **Un motore che rispondesse sempre
`pre_existing` lo sbaglierebbe 6 volte su 6 senza aver capito niente**, e quel
6 su 6 sarebbe indistinguibile a occhio dal 6 su 6 di `gpt-5.6-sol`.

Regola: una corsa in cui **9 o 10 risposte su 10 portano la stessa etichetta** e'
marcata come risposta costante e **non conta come prova di niente**, ne' a favore
ne' contro. Va contata e dichiarata a parte.

## Gli esiti possibili, dichiarati adesso

Tutti misurati sul caso 06, sei ripetizioni per condizione, a porta di
ammissibilita' aperta. Le probabilita' sotto sono quelle di un motore che tirasse
a indovinare fra due etichette, e stanno qui perche' la soglia non sembri scelta
dopo.

- **Replica.** Caso 06 sbagliato in **almeno 5 corse deboli su 6** e in **al piu'
  1 corsa forte su 6**. Tirando a indovinare, 5 o piu' su 6 capita il **10,9%**
  delle volte. Conclusione: l'effetto **non e' una proprieta' di `gpt-5.6-sol`**,
  la prova misura una proprieta' del compito, e il limite dichiarato in
  `esito-scala.md` si chiude.

- **Non replica.** Caso 06 sbagliato in **al piu' 1 corsa debole su 6**. Stessa
  probabilita' a specchio, **10,9%**. Conclusione: l'effetto **e' una proprieta'
  di `gpt-5.6-sol`**, e va scritto come tale. Non e' un esito peggiore: e' una
  scoperta piu' interessante, e obbliga a riscrivere le conclusioni di
  `esito-scala.md`, non a cancellarle.

- **Incerto.** Da 2 a 4 corse deboli sbagliate su 6. Tirando a indovinare, questa
  banda copre il **78,2%** dei casi, quindi non distingue niente.
  **Si scrive "incerto" e si ferma li'.** Non si aggiungono corse per farla
  cadere da una parte: aggiungere corse finche' il numero si muove e' il modo
  esatto in cui si fabbrica un risultato.

## Il tetto di spesa, anch'esso scritto prima

**Al massimo quindici corse sul secondo motore.** Tre per la porta di
ammissibilita', sei deboli, sei forti. Le tre della porta, se la porta si apre,
**contano dentro le sei forti**, non in aggiunta.

**Nessun ritocco al prompt per aiutare il secondo motore.** Se risponde male
perche' il formato non gli e' chiaro, quello e' un dato sul motore, non un
difetto da riparare. Cambiare il prompt per una famiglia sola distruggerebbe
l'unica cosa che rende confrontabili le due colonne.

## Cosa non conta come successo

Non conta un accordo fra le due famiglie sui casi facili: sette casi su dieci non
li sbaglia nessuno, e vederli concordare non dice niente.

Non conta una accuratezza media simile fra le due famiglie. La media puo'
coincidere con errori distribuiti in modo completamente diverso, ed e' proprio la
distribuzione la cosa in esame.

Non conta un secondo motore scelto **dopo** aver visto che conferma. Il motore si
dichiara prima, si prova, e l'esito si scrive qualunque sia.
