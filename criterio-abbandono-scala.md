# Criterio di abbandono della terza strada, scritto prima di costruire

Scritto il 01/08/2026, **prima** che esistesse una sola fixture grande e prima di
qualunque corsa su di esse. Serve a impedire l'unica mossa che renderebbe inutile
tutto il lavoro precedente: guardare i numeri e poi decidere cosa considerare un
successo.

Il criterio vecchio, "se nessun modello sbaglia la prova e' troppo facile", ha
fatto il suo lavoro ma si e' rivelato **troppo debole**: il 01/08 un solo errore
su 65 risposte, mai riprodotto, era formalmente un modello che sbaglia. Non lo
era in nessun senso utile. Questo criterio lo sostituisce per il dataset grande.

## La condizione minima perche' l'eval sia utilizzabile

Misurata su **sei ripetizioni della stessa condizione**, dove la condizione
debole e' `--config model_reasoning_effort="low" --vista frammento --rilievo
impreciso` e quella forte e' lo sforzo predefinito con vista intera e rilievo
preciso.

**A. Errore riproducibile.** Esiste almeno un caso grande che sbaglia in
**almeno 3 ripetizioni su 6** della condizione debole.

Tre su sei e' la soglia, e non e' arbitraria: e' il doppio di quello che si e'
gia' visto comportarsi come rumore. Un caso che sbaglia una o due volte su sei
**non conta**, per quanto interessante sia il caso.

**B. Errore attribuibile alla condizione.** Lo stesso caso sbaglia in **al piu' 1
ripetizione su 6** della condizione forte.

Senza B, un caso che sbaglia sempre e ovunque sarebbe solo un caso ambiguo o una
fixture rotta, non una misura di difficolta'.

## Gli esiti possibili, dichiarati adesso

- **A e B entrambe vere:** l'eval discrimina. Si tiene, si scrive quanto vale, e
  il caso che discrimina diventa il modello per costruirne altri.
- **A vera e B falsa:** il caso e' difficile per tutti. Sospetto di fixture
  ambigua: si rilegge il caso, e se e' ambiguo si **esclude**, come fa la
  versione B con i casi che la definizione non decide. Non si tiene un caso che
  sbaglia perche' non e' chiaro.
- **A falsa:** l'eval non discrimina nemmeno con la scala. **Si chiude.** La
  scala era l'ultima delle tre spiegazioni, e chiuderla chiude l'item 9. Quello
  che resta si tiene come oggetto di metodo, non come strumento di misura.

## I due tetti di spesa, anch'essi scritti prima

**Un solo giro di riparazione delle fixture.** `build_gold.py` segnala le fixture
che non si comportano come chi le ha scritte credeva. Si riparano una volta. Una
fixture che dopo la riparazione ancora non deriva la gold attesa **si butta**,
non si insegue: e' la fixture a essere confusa, e una fixture confusa avvelena
qualsiasi numero le si costruisca attorno.

**Al massimo quattordici corse.** Sei nella condizione debole, sei nella
condizione forte, due di riserva per un caso ambiguo da riesaminare. Oltre, si
sta comprando precisione su una domanda gia' risposta.

## Cosa non conta come successo

Non conta un errore che compare in una condizione intermedia non prevista qui.
Non conta un errore su un caso piccolo, che gia' sappiamo essere rumore. Non
conta abbassare ancora lo sforzo di ragionamento finche' qualcosa si rompe: a
sforzo sufficientemente basso qualunque prova si rompe, e non direbbe niente
sulla prova.
