"""Da "k giusti su n" alla fascia di tassi veri compatibili con quel dato.

Esiste perche' senza di lui i numeri di questo repository si leggono male, e li
ho letti male io per primo. Un'accuratezza di 0.70 misurata su 30 risposte non
vuol dire "questo motore vale 0.70": vuol dire che il suo valore vero sta da
qualche parte in una fascia larga, e la fascia va detta insieme al numero.

La regola pratica da ricordare: **l'incertezza vale circa 1 diviso la radice di
n**, dove n e' il numero di risposte, non di corse. Trenta risposte danno circa
0.18, cento ne danno 0.10, e per dimezzare l'incertezza servono quattro volte i
dati.

Uso:  py -3 fascia_tassi.py 21 30
      py -3 fascia_tassi.py            # tutte le condizioni misurate qui dentro
"""
import sys
from math import comb


def probabilita_esatta(k, n, p):
    """Probabilita' di vedere esattamente k giusti su n, se il tasso vero e' p."""
    return comb(n, k) * p**k * (1 - p) ** (n - k)


def almeno_altrettanto_lontano(k, n, p):
    """Probabilita' di un risultato lontano da p almeno quanto lo e' k.

    E' la domanda giusta, e non "quanto e' raro proprio k": con n grande ogni
    singolo valore e' raro, quindi guardare quello farebbe sembrare sorprendente
    qualunque misura.
    """
    atteso = n * p
    distanza = abs(k - atteso)
    return sum(probabilita_esatta(i, n, p)
               for i in range(n + 1)
               if abs(i - atteso) >= distanza - 1e-9)


def fascia(k, n, soglia=0.05, passi=1000):
    """I tassi veri che il dato non smentisce, alla soglia data."""
    dentro = [p / passi for p in range(passi + 1)
              if almeno_altrettanto_lontano(k, n, p / passi) >= soglia]
    return (min(dentro), max(dentro)) if dentro else (None, None)


def decide(k, n, soglia_porta=0.80):
    """Il verdetto onesto contro una soglia: sotto, sopra, oppure non determinato.

    Tre esiti e non due. Una fascia a cavallo della soglia non e' una bocciatura:
    e' una misura che non basta a decidere, e chiamarla bocciatura attribuisce al
    motore una debolezza che i dati non mostrano.
    """
    basso, alto = fascia(k, n)
    if alto < soglia_porta:
        return "sotto la soglia"
    if basso > soglia_porta:
        return "sopra la soglia"
    return "NON DETERMINATO"


# Le condizioni forti misurate il 01/08/2026, con le risposte davvero raccolte.
# I conteggi si rifanno da `tabella_corse.py`, che li ricalcola dai file.
MISURATE = [
    ("codex, 10 corse", 100, 100),
    ("codex, sole 3 corse", 30, 30),
    ("qwen2.5-coder:7b, 3 corse", 21, 30),
    ("qwen2.5-coder:14b, 3 corse", 16, 25),
    ("claude-opus-5, 3 corse", 18, 30),
    ("llama3.2, 3 corse", 9, 28),
]


def main():
    if len(sys.argv) == 3:
        k, n = int(sys.argv[1]), int(sys.argv[2])
        basso, alto = fascia(k, n)
        print("visto     : %d su %d = %.2f" % (k, n, k / n))
        print("fascia    : %.2f - %.2f  (larga %.2f)" % (basso, alto, alto - basso))
        print("contro 0.80: %s" % decide(k, n))
        return 0

    print("%-28s %-12s %-14s %s" % ("condizione", "misurato", "fascia vera", "contro 0.80"))
    print("-" * 76)
    for nome, k, n in MISURATE:
        basso, alto = fascia(k, n)
        print("%-28s %-12s %.2f - %.2f    %s"
              % (nome, "%d/%d = %.2f" % (k, n, k / n), basso, alto, decide(k, n)))
    print("-" * 76)
    print("La soglia 0.80 e' quella della porta P2 in criterio-abbandono-famiglie.md.")
    print("Codex e' in tabella come metro, non come concorrente: vedi esito-famiglie.md.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
