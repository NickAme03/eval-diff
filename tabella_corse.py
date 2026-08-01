"""Tabella di tutte le corse, ricalcolata dai file a ogni esecuzione.

Esiste perche' i numeri di un rapporto vanno ricalcolabili da chi li legge: se
qualcuno contesta una riga, esegue questo e la discussione finisce, esattamente
come per la gold derivata eseguendo.

Ogni corsa viene valutata **sull'insieme di casi a cui ha davvero risposto**, e
la colonna `casi` lo dichiara. Serve perche' il dataset e' cresciuto da cinque a
dieci casi il 01/08: invalidare le tredici corse precedenti avrebbe cancellato
lo storico, e valutarle sul dataset nuovo avrebbe prodotto punteggi falsi.

Le corse anteriori a `parametri.json` non hanno i propri parametri su disco.
Sono elencate qui sotto a mano, con la fonte dichiarata, invece di scrivere a
posteriori un file che sembrerebbe registrato sul momento.

Uso:  py -3 tabella_corse.py
"""
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).parent
sys.path.insert(0, str(ROOT))

import scorer  # noqa: E402

LEGGENDA = {
    "gpt-predefinito": ("alto", "intera", "preciso"),
    "gpt-frammento": ("alto", "frammento", "preciso"),
    "gpt-impreciso-frammento": ("alto", "frammento", "impreciso"),
    "gpt-impreciso-intera": ("alto", "intera", "impreciso"),
}


def parametri(etichetta):
    path = ROOT / "corse" / etichetta / "parametri.json"
    if path.is_file():
        p = json.loads(path.read_text(encoding="utf-8-sig"))
        sforzo = "alto"
        for c in p.get("config", []):
            if "model_reasoning_effort" in c:
                sforzo = c.split("=", 1)[1].strip('"')
        return sforzo, p["vista"], p["rilievo"], "parametri.json"
    if etichetta in LEGGENDA:
        return LEGGENDA[etichetta] + ("dichiarato a mano",)
    return "?", "?", "?", "ignoto"


def valuta(risposte, gold):
    """Punteggio sul solo insieme di casi a cui la corsa ha risposto."""
    validi = {c for c, v in gold.items() if not v["escluso"]}
    chiavi = set(risposte)
    estranee = chiavi - validi
    if estranee:
        return None, "risposte per casi inesistenti o esclusi: %s" % (
            ", ".join(sorted(estranee)))
    sbagliate = [c for c in chiavi if risposte[c] not in scorer.ETICHETTE]
    if sbagliate:
        return None, "etichette non valide: %s" % ", ".join(sorted(sbagliate))
    parziale = {c: v for c, v in gold.items() if c in chiavi}
    return scorer.punteggio(risposte, parziale), None


def per_taglia(esito, gold):
    conteggi = {}
    for case_id, v in esito["per_caso"].items():
        t = gold[case_id].get("taglia", "piccola")
        giusti, totali = conteggi.get(t, (0, 0))
        conteggi[t] = (giusti + (1 if v["giusto"] else 0), totali + 1)
    return conteggi


def main():
    gold = scorer.carica_gold(ROOT)
    validi = [c for c, v in gold.items() if not v["escluso"]]
    sbagli = {c: 0 for c in validi}
    righe = []

    for path in sorted(ROOT.glob("risposte-*.json")):
        etichetta = path.name[len("risposte-"):-len(".json")]
        esito, errore = valuta(scorer.leggi_json(path), gold)
        if errore:
            righe.append((etichetta, None, errore))
            continue
        for case_id, v in esito["per_caso"].items():
            if not v["giusto"]:
                sbagli[case_id] += 1
        righe.append((etichetta, parametri(etichetta),
                      (esito, per_taglia(esito, gold))))

    print("%-40s %-7s %-10s %-10s %-9s %s" % (
        "corsa", "sforzo", "vista", "rilievo", "casi", "esito"))
    print("-" * 100)
    for etichetta, p, dato in righe:
        if p is None:
            print("%-40s NON VALIDA: %s" % (etichetta, dato))
            continue
        esito, taglie = dato
        dettaglio = " ".join("%s %d/%d" % (t, g, n)
                             for t, (g, n) in sorted(taglie.items()))
        print("%-40s %-7s %-10s %-10s %-9d %d/%d (%.2f)   %s" % (
            etichetta, p[0], p[1], p[2], esito["casi_valutati"],
            esito["giusti"], esito["casi_valutati"], esito["accuratezza"],
            dettaglio))

    print("-" * 100)
    pavimento = scorer.pavimento_posizionale(gold)
    print("pavimento posizionale sul dataset attuale (%d casi): %.2f"
          % (len(validi), pavimento["accuratezza"]))

    print("\nSbagli per caso, su tutte le corse che lo comprendevano:")
    for case_id in sorted(validi):
        print("  %-32s %-9s %d" % (
            case_id, gold[case_id].get("taglia", "piccola"), sbagli[case_id]))

    fonti = [(e, p[3]) for e, p, _ in righe if p and p[3] != "parametri.json"]
    if fonti:
        print("\nParametri presi da:")
        for etichetta, fonte in fonti:
            print("  %-38s %s" % (etichetta, fonte))
    return 0


if __name__ == "__main__":
    sys.exit(main())
