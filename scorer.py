"""Il pezzo che corregge. Deterministico, nessun modello giudice.

Prende un file di risposte nella forma {"case_id": "etichetta", ...} e lo
confronta con gold.json. Non guarda le motivazioni e non guarda file o riga:
misura una classificazione binaria e basta, come deciso il 01/08.

Riporta anche il punteggio che prenderebbe il criterio posizionale, cioe'
rispondere introduced_by_diff ogni volta che il rilievo punta a una riga toccata
dal diff. Quel numero e' il pavimento: una risposta che non lo batte non ha
capito il compito, ha confrontato numeri di riga.

Uso:  py -3 scorer.py risposte.json
"""
import json
import pathlib
import sys

ETICHETTE = ("introduced_by_diff", "pre_existing")


def leggi_json(path):
    """Legge con utf-8-sig e non con utf-8.

    Su Windows i file scritti da PowerShell con Out-File portano un BOM in
    testa, e utf-8 puro lo rifiuta con un traceback invece che con un
    messaggio. utf-8-sig legge entrambe le forme.
    """
    testo = pathlib.Path(path).read_text(encoding="utf-8-sig")
    return json.loads(testo)


def carica_gold(root):
    path = root / "gold.json"
    if not path.is_file():
        raise SystemExit("gold.json non esiste: esegui prima build_gold.py")
    return leggi_json(path)


def valida(risposte, gold):
    """Restituisce la lista degli errori di forma. Non scusa niente."""
    errori = []
    if not isinstance(risposte, dict):
        return ["il file delle risposte non e' un oggetto {case_id: etichetta}"]

    attesi = {c for c, v in gold.items() if not v["escluso"]}
    for case_id in sorted(attesi - set(risposte)):
        errori.append("manca la risposta per %s" % case_id)
    for case_id in sorted(set(risposte) - set(gold)):
        errori.append("risposta per un caso che non esiste: %s" % case_id)
    for case_id in sorted(set(risposte) & set(gold)):
        if gold[case_id]["escluso"]:
            errori.append("risposta per un caso escluso: %s" % case_id)
        elif risposte[case_id] not in ETICHETTE:
            errori.append("etichetta non valida per %s: %r" % (
                case_id, risposte[case_id]))
    return errori


def punteggio(risposte, gold):
    matrice = {v: {p: 0 for p in ETICHETTE} for v in ETICHETTE}
    per_caso = {}
    for case_id, voce in gold.items():
        if voce["escluso"]:
            continue
        vera, data = voce["gold"], risposte[case_id]
        matrice[vera][data] += 1
        per_caso[case_id] = {"gold": vera, "risposta": data, "giusto": vera == data}

    totali = sum(sum(r.values()) for r in matrice.values())
    giusti = sum(matrice[e][e] for e in ETICHETTE)

    per_classe = {}
    for e in ETICHETTE:
        n = sum(matrice[e].values())
        per_classe[e] = {"casi": n, "giusti": matrice[e][e],
                         "accuratezza": (matrice[e][e] / n) if n else None}

    viste = [v["accuratezza"] for v in per_classe.values()
             if v["accuratezza"] is not None]
    return {
        "casi_valutati": totali,
        "giusti": giusti,
        "accuratezza": (giusti / totali) if totali else None,
        "accuratezza_bilanciata": (sum(viste) / len(viste)) if viste else None,
        "per_classe": per_classe,
        "matrice_confusione": matrice,
        "per_caso": per_caso,
    }


def pavimento_posizionale(gold):
    """Cosa prenderebbe chi risponde guardando solo se la riga e' toccata."""
    finte = {
        case_id: ("introduced_by_diff" if voce["diff_touches_finding_line"]
                  else "pre_existing")
        for case_id, voce in gold.items() if not voce["escluso"]
    }
    return punteggio(finte, gold)


def main():
    if len(sys.argv) != 2:
        raise SystemExit("uso: py -3 scorer.py risposte.json")

    root = pathlib.Path(__file__).parent
    gold = carica_gold(root)
    try:
        risposte = leggi_json(sys.argv[1])
    except json.JSONDecodeError as exc:
        print("RISPOSTE NON VALIDE, niente punteggio:")
        print("  il file non e' JSON leggibile: %s" % exc)
        return 2

    errori = valida(risposte, gold)
    if errori:
        print("RISPOSTE NON VALIDE, niente punteggio:")
        for e in errori:
            print("  " + e)
        return 2

    esito = punteggio(risposte, gold)
    pavimento = pavimento_posizionale(gold)

    print("Casi valutati: %d" % esito["casi_valutati"])
    print("Accuratezza:            %.2f" % esito["accuratezza"])
    print("Accuratezza bilanciata: %.2f" % esito["accuratezza_bilanciata"])
    print("Pavimento posizionale:  %.2f" % pavimento["accuratezza"])
    print("\nPer classe:")
    for e, v in esito["per_classe"].items():
        print("  %-20s %d/%d" % (e, v["giusti"], v["casi"]))
    print("\nSbagliati:")
    sbagliati = [c for c, v in esito["per_caso"].items() if not v["giusto"]]
    for c in sbagliati:
        v = esito["per_caso"][c]
        print("  %-32s gold=%-18s risposta=%s" % (c, v["gold"], v["risposta"]))
    if not sbagliati:
        print("  nessuno")

    if esito["accuratezza"] <= pavimento["accuratezza"]:
        print("\nATTENZIONE: non batte il pavimento posizionale.")

    (root / "ultimo-punteggio.json").write_text(
        json.dumps({"esito": esito, "pavimento_posizionale": pavimento},
                   indent=2, ensure_ascii=False), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
