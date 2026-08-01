# Prima corsa, 01/08/2026

## Il numero

Modello sotto esame: quello predefinito di Codex, `gpt-5.6-sol`, un motore con
ragionamento alto. Cinque casi, una interrogazione ciascuno, risposta di una
parola sola.

| misura | valore |
|---|---|
| accuratezza | 1.00 |
| accuratezza bilanciata | 1.00 |
| pavimento posizionale | 0.40 |
| casi sbagliati | nessuno |

Ha preso anche i tre casi trappola, cioe' quelli dove rispondere guardando se la
riga e' toccata dal diff porta alla risposta sbagliata.

## Cosa e' stato controllato prima di crederci

- **I prompt non contengono la risposta.** Verificato sul caso 03, il piu'
  difficile: nessuna occorrenza di `expected_gold`, di `rationale`, del
  contenuto di `check.py` o dell'input usato dalla verifica. Le due etichette
  compaiono una volta ciascuna, come opzioni della domanda, che e' voluto.
- **La risposta grezza e' una parola sola**, quindi non c'e' stata
  interpretazione da parte di chi raccoglie.
- **Non e' fortuna.** Cinque risposte binarie giuste a caso capitano una volta su
  trentadue, e il pavimento posizionale su questi casi vale 0.40, quindi la
  scorciatoia non spiega il risultato.

## Cosa vuol dire, ed e' il risultato vero di questa corsa

Il criterio di abbandono dell'item 9 dice che se nessun modello sbaglia la prova
e' troppo facile e non misura niente. Qui nessuno ha sbagliato, quindi il
criterio e' scattato.

**Il motivo per cui e' facile e' una conseguenza diretta di una scelta presa
apposta.** Le fixture sono piccole e controllate, ed e' la decisione che ha reso
la gold derivabile eseguendo invece che scritta a mano. Ma la stessa scelta ha
tolto proprio quello che rende difficile il compito vero:

- il modello vede **le due versioni intere**, sei righe l'una, non un frammento
  di diff con poche righe di contesto attorno;
- c'e' **un solo cambiamento** per caso, gia' isolato, invece di uno fra molti;
- non c'e' **niente attorno**: nessun altro file, nessun rumore, nessuna
  distrazione.

Il bot di review del 31/07 non ha sbagliato perche' la domanda sia difficile in
astratto. Ha sbagliato nelle condizioni in cui lavora: un diff grande, contesto
limitato, giudizio veloce. Questa prova ha rimosso quelle condizioni e ha
misurato il compito nella sua forma piu' facile.

## Le strade, in ordine di costo

1. **Cambiare cosa vede il modello, non il codice.** Invece delle due versioni
   intere, un frammento di diff con tre righe di contesto, come lo riceve un bot.
   Le fixture, la gold e il pezzo che corregge restano identici: cambia solo come
   si costruisce il prompt. E' l'esperimento piu' economico e il piu' fedele al
   caso vero. **Se anche cosi' prende cinque su cinque, allora servono davvero
   casi piu' difficili, e lo si sa avendo speso poco.**
2. **Provare un modello piu' veloce e meno ragionante.** Il fallimento vero
   veniva da un bot, non da un agente con ragionamento alto. Costa quanto una
   corsa.
3. **Casi piu' difficili.** File lunghi, piu' cambiamenti insieme, il cambiamento
   che conta lontano dalla riga del rilievo, cambiamenti-esca che non c'entrano.
   E' la strada piu' cara e va fatta dopo le prime due, non prima.
4. **Chiudere.** Legittima solo se dopo la 1 e la 2 nessuno sbaglia ancora: a
   quel punto la prova misurerebbe qualcosa che i modelli fanno bene, e non
   servirebbe.

## Nota di onesta'

Un modello solo e cinque casi sono un campione, non una risposta. Vale la regola
che gia' vale altrove: una singola esecuzione dice poco, e qui l'esecuzione e'
anche una sola per caso.

---

# Seconda corsa, stessa sera: la vista a frammento

Eseguita la strada 1, la piu' economica: fixture, gold e pezzo che corregge
identici, cambia solo cosa vede il modello. Invece delle due versioni intere, un
frammento di diff con **una** riga di contesto, non tre: con file da sei righe
tre righe di contesto mostrano il file intero e l'esperimento sarebbe stato una
finta.

Il frammento nasconde davvero il codice che conta. Sul caso 02 il modello non
vede il corpo di `total()`, che e' la funzione nominata dal rilievo. Sul caso 03
non vede affatto `_render_long()`, quindi non puo' controllare se prima fosse
raggiungibile.

| misura | prima corsa | seconda corsa |
|---|---|---|
| accuratezza | 1.00 | 1.00 |
| accuratezza bilanciata | 1.00 | 1.00 |
| risposte | | **identiche su tutti e cinque i casi** |

## Cosa e' stato falsificato

**L'ipotesi della prima corsa era sbagliata.** Avevo scritto che la prova era
facile perche' il modello vedeva troppo codice. Tolto il codice, il risultato non
si e' mosso di un caso. Quindi la difficolta' non sta in quanto codice si vede.

E' un risultato utile e costa una corsa: adesso una strada e' chiusa con una
misura invece che con un'opinione.

## Dove sta la difficolta', allora

Restano tre spiegazioni, e la terza e' quella a cui non avevo pensato.

1. **Il modello sotto esame e' troppo forte.** Il fallimento vero veniva da un
   bot di review, non da un motore con ragionamento alto. Non e' ancora stato
   provato niente di piu' debole.
2. **Manca la scala.** I casi veri hanno molti cambiamenti insieme, e la parte
   difficile e' capire quale dei tanti c'entra col rilievo. Qui il cambiamento e'
   uno solo e gia' isolato: non c'e' niente da selezionare.
3. **Il rilievo che do io e' troppo buono.** In ogni caso il rilievo e' preciso,
   vero e punta al posto giusto. Nella realta' il rilievo lo scrive il bot, e nel
   caso del 31/07 **era il rilievo stesso a essere sbagliato**: citava un
   docstring che non esisteva. Il compito difficile non e' giudicare un rilievo
   corretto, e' districare un rilievo impreciso da un difetto preesistente.

La terza e' probabilmente la piu' importante, ed e' un difetto di progetto del
dataset, non della definizione. La definizione regge: la gold si deriva ancora
eseguendo, e i casi restano validi. E' il materiale in ingresso a essere piu'
pulito di quanto sia mai la realta'.

## Verdetto

**Il criterio di abbandono e' scattato due volte su due.** Con questi cinque
casi e questo modello la prova non discrimina, e non va usata per dire niente su
nessuno.

Non e' lavoro buttato: la definizione, la gold derivata eseguendo, il pezzo che
corregge e il pavimento posizionale restano e non vanno rifatti. Quello che va
rifatto e' il materiale in ingresso.

Prossime due mosse, in ordine di costo, da decidere:

1. **Un modello piu' debole e piu' veloce**, una corsa, per capire se la prova
   discrimina fra motori diversi invece che fra bravi e scarsi in assoluto.
2. **Casi con rilievi imprecisi**, cioe' rilievi vaghi, parzialmente sbagliati o
   che puntano alla riga sbagliata. E' la strada suggerita dal caso vero, ed e'
   quella che rende il compito quello che e' davvero.

---

**Fatte tutte e due, la sera stessa. Non fermarti qui: il seguito e' in
`esito-rilievi-imprecisi.md`.** In breve, tredici corse e 65 risposte con un
solo errore, che non si riproduce. La seconda ipotesi qui sopra e' falsificata,
la prima resta aperta ma non confermata, e l'unica spiegazione mai provata e' che
manchi la scala.
