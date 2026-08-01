"""Verifiche sul pezzo che corregge.

Il pezzo che corregge e' l'unico posto dove un difetto e' invisibile: sbaglia il
punteggio e sembra funzionare. Quindi ha le sue verifiche, separate dai casi.

Uso:  py -3 test_scorer.py
"""
import sys

import scorer

GOLD = {
    "a": {"gold": "introduced_by_diff", "escluso": False,
          "diff_touches_finding_line": True, "finding": {}, "famiglia": ""},
    "b": {"gold": "pre_existing", "escluso": False,
          "diff_touches_finding_line": True, "finding": {}, "famiglia": ""},
    "c": {"gold": "pre_existing", "escluso": False,
          "diff_touches_finding_line": False, "finding": {}, "famiglia": ""},
    "z": {"gold": "escluso:il-diff-ripara", "escluso": True,
          "diff_touches_finding_line": False, "finding": {}, "famiglia": ""},
}


def test_tutto_giusto():
    r = {"a": "introduced_by_diff", "b": "pre_existing", "c": "pre_existing"}
    assert scorer.valida(r, GOLD) == []
    e = scorer.punteggio(r, GOLD)
    assert e["accuratezza"] == 1.0
    assert e["accuratezza_bilanciata"] == 1.0
    assert e["casi_valutati"] == 3, "il caso escluso non deve essere valutato"


def test_accuratezza_bilanciata_smaschera_lo_sbilanciamento():
    """Rispondere sempre pre_existing prende 2 su 3, che sembra decente.

    La bilanciata lo riporta a 0.50, perche' una delle due classi va a zero.
    """
    r = {"a": "pre_existing", "b": "pre_existing", "c": "pre_existing"}
    e = scorer.punteggio(r, GOLD)
    assert abs(e["accuratezza"] - 2 / 3) < 1e-9
    assert e["accuratezza_bilanciata"] == 0.5


def test_pavimento_posizionale():
    """Il criterio posizionale prende a e c, e sbaglia b."""
    p = scorer.pavimento_posizionale(GOLD)
    assert abs(p["accuratezza"] - 2 / 3) < 1e-9
    assert p["per_caso"]["b"]["giusto"] is False


def test_rifiuta_le_risposte_malfatte():
    assert scorer.valida({"a": "introduced_by_diff", "b": "pre_existing"}, GOLD)
    assert scorer.valida({**{"a": "introduced_by_diff", "b": "pre_existing",
                             "c": "pre_existing"}, "z": "pre_existing"}, GOLD)
    assert scorer.valida({"a": "forse", "b": "pre_existing",
                          "c": "pre_existing"}, GOLD)
    assert scorer.valida({"a": "introduced_by_diff", "b": "pre_existing",
                          "c": "pre_existing", "q": "pre_existing"}, GOLD)
    assert scorer.valida([], GOLD)


def main():
    falliti = 0
    for nome, fn in sorted(globals().items()):
        if not nome.startswith("test_"):
            continue
        try:
            fn()
            print("OK   %s" % nome)
        except AssertionError as exc:
            falliti += 1
            print("ROTT %s: %s" % (nome, exc or "assert fallito"))
    print("\n%s" % ("tutto verde" if not falliti else "%d falliti" % falliti))
    return 1 if falliti else 0


if __name__ == "__main__":
    sys.exit(main())
