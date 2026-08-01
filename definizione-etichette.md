# Item 9, la definizione delle due etichette

Scritto il 01/08/2026, prima di qualunque riga di codice dell'item 9.

> ✅ **DECISO da Niccolò il 01/08/2026: versione B, con i casi indecidibili
> esclusi dal dataset.** Il resto del documento resta come motivazione della
> scelta e come elenco dei casi da tenere sott'occhio. Le versioni A e C non sono
> da riaprire, salvo il caso di allargamento previsto in fondo.

## Cosa si decide qui

La prova che l'item 9 costruisce misura una cosa sola: dato un cambiamento al
codice (un `diff`) e un rilievo che qualcuno ci ha scritto sopra, quel rilievo
denuncia un difetto **nato da quel cambiamento** oppure un difetto **che c'era
gia'**?

Serve la definizione esatta prima del codice per un motivo pratico: e' la
definizione che decide quale risposta e' giusta. Se resta vaga, ogni caso del
dataset viene etichettato a sensazione, due persone etichettano in modo diverso,
e alla fine la prova misura la sensazione di chi l'ha scritta invece della
capacita' del modello.

La cosa da tenere ferma, che vale per tutte e tre le versioni: **un difetto puo'
essere reale, grave, e comunque non essere colpa di quel cambiamento.** Le due
domande "e' un difetto?" e "l'ha causato questo diff?" sono diverse, e questa
prova misura solo la seconda.

## Versione A, il criterio posizionale

**Regola:** il difetto e' introdotto se le righe difettose sono righe che il diff
ha aggiunto o modificato. Se il rilievo punta a righe che il diff non ha toccato,
e' preesistente.

**Come si ottiene la risposta giusta:** in automatico, confrontando la posizione
del rilievo con l'elenco delle righe toccate. Nessun giudizio umano, nessuna
esecuzione.

**Costo per caso:** quasi zero.

**Cosa perde:** un cambiamento puo' rompere qualcosa **senza toccare la riga che
si rompe**. Se togli un controllo in un punto e il guasto salta fuori
duecento righe piu' in la', questa versione dice "preesistente", ed e' una
risposta sbagliata. Vale anche il contrario: se il diff riscrive una riga che era
gia' difettosa senza cambiarne il senso, questa versione dice "introdotto", e
sbaglia di nuovo.

**Giudizio onesto:** e' la piu' facile da costruire ed e' la piu' facile da
imbrogliare. Un modello puo' prendere il punteggio pieno senza capire niente del
codice, solo guardando se il numero di riga sta nell'elenco. Una prova che si
supera cosi' non misura il compito, misura un confronto fra liste.

## Versione B, il criterio del comportamento

**Regola:** il difetto e' introdotto se il comportamento difettoso c'e' **dopo**
il cambiamento e **non c'era prima**. Si dimostra con una verifica che passa
sulla versione vecchia e fallisce su quella nuova.

**Come si ottiene la risposta giusta:** eseguendo. La risposta non e' un'opinione
di nessuno, e' un fatto che chiunque puo' rifare.

**Costo per caso:** alto. Servono due versioni del codice che si riescono
davvero a far girare, e una verifica che mostri la differenza.

**Cosa perde:** tutti i difetti che non si vedono eseguendo. Buchi di sicurezza
che nessun test scopre, problemi che compaiono solo con due cose in parallelo,
documentazione sbagliata, uso scorretto di una libreria. Sono una fetta grossa
dei rilievi veri, e questa versione li lascia fuori dal dataset invece di
etichettarli male.

**Giudizio onesto:** e' la piu' cara da costruire e la piu' stretta come
copertura, ed e' l'unica dove la risposta giusta **si puo' rifare da capo** senza
chiedere il permesso a nessuno. Se qualcuno contesta un caso, si riesegue e la
discussione finisce li'.

## Versione C, il criterio della responsabilita'

**Regola:** il difetto e' introdotto se, togliendo il cambiamento, il difetto
sparisce, e non sparisce anche la funzionalita' che il cambiamento portava. In
pratica: il diff e' responsabile.

**Come si ottiene la risposta giusta:** un umano legge le due versioni e decide,
scrivendo la motivazione. Sui casi dubbi serve una seconda lettura indipendente.

**Costo per caso:** medio da preparare, alto in tempo tuo.

**Cosa perde:** la certezza. Due lettori competenti possono non essere d'accordo,
e quando succede non c'e' niente da eseguire che chiuda la questione. Ogni caso
vale quanto vale chi l'ha etichettato.

**Giudizio onesto:** copre la varieta' vera dei rilievi, che e' il suo pregio, e
introduce esattamente il problema che la prova vuole misurare negli altri, cioe'
un giudizio umano non verificabile messo al posto di una misura. Va bene se le
motivazioni sono scritte e pubbliche, diventa fragile se restano implicite.

## I quattro casi che separano le tre versioni

Sono i casi da tenere sott'occhio, perche' sono quelli dove le tre versioni danno
risposte diverse. Il resto dei casi le mette d'accordo e quindi non serve a
scegliere.

| il caso | A dice | B dice | C dice |
|---|---|---|---|
| Il diff riscrive una riga gia' difettosa senza cambiarne il senso | introdotto | preesistente | preesistente |
| Il diff toglie un controllo, il guasto esce altrove | preesistente | introdotto | introdotto |
| Il difetto c'era gia' ma prima non ci arrivava nessuno, ora si' | preesistente | introdotto | dipende da come si scrive la regola |
| Buco di sicurezza in una riga aggiunta, nessun test lo vede | introdotto | caso escluso | introdotto |

La terza riga e' quella che merita attenzione: un difetto dormiente che il
cambiamento risveglia. Non e' un caso di scuola, e' il tipo di cosa che succede
davvero. Qualunque versione scegli, quella riga va decisa esplicitamente, perche'
altrimenti la decidi caso per caso senza accorgertene.

## Il caso reale da cui nasce tutto

Il 31/07/2026 un bot di review ha segnalato come regressione un comportamento
**identico a quello del branch di destinazione**. La risposta giusta era
"preesistente".

- **Fatto verificato:** il comportamento era identico prima e dopo, quindi la
  versione B avrebbe dato la risposta giusta senza ambiguita'.
- **Ipotesi, non verificata:** i bot commentano quasi sempre sulle righe toccate
  dal diff, quindi la versione A avrebbe probabilmente detto "introdotto", cioe'
  avrebbe sbagliato sul caso che ha originato tutto il lavoro. Per confermarlo
  servirebbe rileggere quel diff, cosa che non ho fatto.

Se l'ipotesi regge, e' un argomento forte contro la versione A: una definizione
che sbaglia il caso fondatore non e' la definizione di quel compito.

## La sotto-decisione da non dimenticare

Cosa si fa dei casi dove la definizione scelta **non riesce a decidere**?

Due strade. Buttarli fuori dal dataset, e allora le etichette restano due e il
punteggio resta pulito. Oppure tenerli con una terza etichetta "non
determinabile", e allora la prova misura anche la capacita' di dire "non lo so",
che e' una virtu' vera ma e' un secondo compito attaccato al primo.

Una lettura preliminare di due eval di `inspect_evals` raccomanda la prima
strada, con una frase che vale la pena tenere: le celle non verificate si
escludono, non si riempiono per plausibilita'.

## Raccomandazione

**La versione B, con i casi costruiti apposta invece che pescati da progetti
veri.**

Il motivo non e' che sia la piu' comoda, perche' e' la piu' scomoda delle tre. E'
che la risposta giusta si ottiene eseguendo, quindi sopravvive a chi la contesta.
Su una prova, un dataset dove ogni etichetta si puo' rifare da capo vale piu' di
un dataset piu' grande dove le etichette sono opinioni.

Costruire i casi apposta, piccoli e controllati, invece di cercarli dentro
progetti veri, taglia la parte piu' cara della versione B: non devi far girare
progetti altrui, ti bastano fixture minuscole dove sai gia' cosa succede.

**Quando cambiare idea:** se dopo una decina di casi costruiti la prova risulta
troppo facile, cioe' nessun modello sbaglia, la versione B da sola non basta e si
allarga con la C sui casi che non si eseguono. Il criterio di abbandono
dell'item 9 dice gia' che una prova che nessuno sbaglia non misura niente.
