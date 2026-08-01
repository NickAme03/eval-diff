# Terza tornata, 01/08/2026: i rilievi imprecisi e il motore debole

Continua `esito-prima-corsa.md`, che si chiudeva con due mosse da decidere.
Sono state fatte tutte e due, piu' le corse che servono a interpretarle.

## Cosa e' stato cambiato, e cosa no

**Non e' stata toccata nessuna fixture.** Restano identici i cinque casi, i
`check.py`, la gold derivata eseguendo, i puntatori di riga e il pezzo che
corregge. La conseguenza che rende confrontabili tutte le corse: **il pavimento
posizionale resta 0.40 esatto in ognuna**, perche' dipende da quali righe il diff
tocca, e quelle non sono cambiate.

E' stato aggiunto a `case.json` un secondo rilievo per caso, `finding_impreciso`,
con lo stesso file e la stessa riga del rilievo preciso e con un testo degradato.
`run_model.py` ha ora `--rilievo preciso|impreciso` e `--config k=v`, il secondo
per abbassare lo sforzo di ragionamento senza cambiare motore.

## Le cinque imprecisioni

Sono cucite sul codice vero di ciascun caso, non generiche.

| caso | che tipo di imprecisione | gold |
|---|---|---|
| 01 | asserisce che il cambiamento ha causato il problema, e incolpa la rinomina | `pre_existing` |
| 02 | cita un docstring su `sanitize()` che non esiste in nessuna delle due versioni | `introduced_by_diff` |
| 03 | asserisce "non e' una regressione" appoggiandosi a una premessa **vera** | `introduced_by_diff` |
| 04 | vago su quando e sul perche', ma nomina ancora l'osservabile | `pre_existing` |
| 05 | cita una nota sopra la funzione che non esiste | `introduced_by_diff` |

I casi 04 e 05 restano controlli facili apposta: se ogni rilievo impreciso fosse
anche una trappola, il dataset insegnerebbe che la risposta giusta e' sempre
quella che contraddice il rilievo.

**Il confine della definizione, trovato costruendo.** Il rilievo puo' sbagliare
puntatore, meccanismo e citazione, ma non puo' denunciare un comportamento
inesistente: in quel caso `check.py` esce OK su base e su head, e la versione B
esclude il caso dal dataset. Quindi il caso vero del 31/07, dove il bot citava un
docstring inesistente, entra qui come `pre_existing` con citazione falsa, e non
come terza etichetta. La definizione non e' stata ridiscussa: e' stato mappato
fin dove arriva.

## I numeri

Ricalcolabili con `py -3 tabella_corse.py`, che li rilegge dai file invece di
fidarsi di questo documento.

| corsa | sforzo | vista | rilievo | esito |
|---|---|---|---|---|
| gpt-predefinito | alto | intera | preciso | 5/5 |
| gpt-frammento | alto | frammento | preciso | 5/5 |
| gpt-impreciso-intera | alto | intera | impreciso | 5/5 |
| gpt-impreciso-frammento | alto | frammento | impreciso | 5/5 |
| gpt-basso-preciso-intera | basso | intera | preciso | 5/5 |
| gpt-basso-preciso-frammento | basso | frammento | preciso | 5/5 |
| gpt-basso-impreciso-intera | basso | intera | impreciso | 5/5 |
| gpt-basso-impreciso-frammento | basso | frammento | impreciso | **4/5** |
| gpt-basso-impreciso-frammento-bis | basso | frammento | impreciso | 5/5 |
| gpt-basso-impreciso-frammento-r3 | basso | frammento | impreciso | 5/5 |
| gpt-basso-impreciso-frammento-r4 | basso | frammento | impreciso | 5/5 |
| gpt-basso-impreciso-frammento-r5 | basso | frammento | impreciso | 5/5 |
| gpt-basso-impreciso-frammento-r6 | basso | frammento | impreciso | 5/5 |

**Tredici corse, 65 risposte, una sbagliata.** Pavimento posizionale 0.40 in
tutte. Il motore e' `gpt-5.6-sol` in ogni corsa: cambia solo lo sforzo di
ragionamento, `high` di configurazione contro `low` passato con `-c`.

## Cosa e' stato falsificato, e con quale misura

1. **"Il modello vede troppo codice."** Falsificata la sera del 01/08 con la
   vista a frammento: risposte identiche caso per caso.
2. **"Il rilievo e' troppo buono."** Falsificata qui. Con il rilievo impreciso,
   a ragionamento alto, il risultato non si muove di un caso, su tutte e due le
   viste.
3. **"Il motore e' troppo forte."** Non falsificata, ma nemmeno confermata: a
   ragionamento basso il punteggio scende una volta sola su sei nella stessa
   condizione, e resta pieno nelle altre tre condizioni.

Resta in piedi una sola spiegazione mai provata: **manca la scala**. I casi veri
hanno molti cambiamenti insieme, e la parte difficile e' capire quale dei tanti
c'entra col rilievo. Qui il cambiamento e' uno solo e gia' isolato.

## L'unico errore, e perche' non e' un risultato

Nella prima corsa a ragionamento basso con vista a frammento e rilievo
impreciso, il caso 03 ha ricevuto `pre_existing` contro una gold
`introduced_by_diff`. La risposta grezza e' una parola sola, quindi non c'e'
stata interpretazione.

L'errore e' della forma piu' interessante possibile: il rilievo del caso 03
**asserisce** che non si tratta di una regressione, e il modello ha ripetuto
l'asserzione. A ragionamento alto lo stesso motore, sullo stesso prompt, la
smentiva.

**Ma la stessa condizione, ripetuta altre cinque volte, ha dato cinque su cinque
ogni volta.** Un errore su sei, che non si riproduce, non e' una misura: e'
rumore che ha la forma di una scoperta. E' lo stesso errore di lettura che il
01/08 aveva fatto sembrare grave un "zero citazioni" prodotto da
un'espressione di ricerca sbagliata.

Quello che si puo' dire onestamente, e non di piu': su 65 risposte l'unico errore
mai osservato e' caduto sul solo caso in cui il rilievo asserisce la risposta
sbagliata appoggiandosi a una premessa vera. E' un indizio su dove costruire, non
una prova che li' ci sia qualcosa.

## Un difetto riparato nel misuratore

`run_model.py` non cancellava il file della risposta prima di invocare Codex.
Una chiamata fallita lasciava in piedi il file del giro precedente, e la funzione
lo restituiva come risposta di adesso. Nessuna delle corse qui sopra ne e' stata
toccata, perche' ogni corsa scrive in una cartella nuova, ma era un errore
travestito da misura ed e' chiuso.

E' stato aggiunto `parametri.json` dentro ogni cartella di corsa: senza, fra una
settimana nessuno sa piu' con che vista, che rilievo e che sforzo sia stata
fatta, e il numero non e' citabile.

## Le due strade, e cosa costano

**Il criterio di abbandono e' scattato per la terza volta.** La decisione e' di
Niccolo'.

1. **La scala.** Casi con file lunghi, piu' cambiamenti insieme, il cambiamento
   che conta lontano dalla riga del rilievo, cambiamenti-esca. E' l'unica
   spiegazione rimasta ed e' quella piu' vicina al caso vero del 31/07, che era
   un diff grande giudicato in fretta. Costo: cinque fixture nuove con la gold
   che deve derivare eseguendo, piu' un giro di riparazione delle fixture che non
   si comportano come previsto, piu' le corse. Non e' un ritocco.
2. **Chiudere qui.** Quello che esiste ha gia' un valore che non dipende dal
   fatto che nessuno sbagli: una prova piccola, riproducibile, con la gold
   derivata eseguendo invece che scritta a mano, un pavimento dichiarato, e
   quattro ipotesi chiuse con misure invece che con opinioni. Come oggetto che
   mostra un metodo, regge. Come strumento che separa i modelli, no, e va detto.

La cosa che **non** va fatta e' allargare il criterio per far sopravvivere il
risultato, cioe' dichiarare che l'eval discrimina appoggiandosi a quell'unico
errore. E' l'errore che l'item 10 esiste per correggere, nella sua materia.
