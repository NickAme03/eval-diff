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
    """Le quattro coordinate di una corsa, piu' la fonte da cui vengono.

    Il motore sta in prima colonna e non in fondo perche' senza di lui la
    tabella mescola due famiglie in un unico elenco, e un'accuratezza smette di
    essere attribuibile a chiunque. Le corse anteriori al 01/08/2026 non hanno
    il campo: sono tutte di codex, come dichiara `esito-scala.md`, e la colonna
    della fonte lo lascia vedere invece di nasconderlo.

    La colonna porta il **nome del modello** e non quello del provider. `--motore
    oss` e' una via di accesso, non una famiglia: llama3.2 e qwen2.5-coder
    passano tutti e due di li', e stamparli entrambi come `oss` li sommerebbe
    nello stesso mucchio. E' lo stesso difetto che questa colonna esiste per
    evitare, una scala piu' in basso.
    """
    path = ROOT / "corse" / etichetta / "parametri.json"
    if path.is_file():
        p = json.loads(path.read_text(encoding="utf-8-sig"))
        motore, modello = p.get("motore", "codex"), p.get("modello", "")
        # Lo sforzo si legge dal config, e quando il config tace non si inventa.
        # Il predefinito "alto" appartiene a codex, che lo documenta. Applicarlo
        # a un altro motore scriverebbe un livello **mai impostato e mai
        # misurato** dentro una colonna che sembra misurata: e' successo per le
        # corse di claude-opus-5, che la tabella dichiarava ad "alto" mentre il
        # loro parametri.json ha `config: []`.
        sforzo = "alto" if motore == "codex" else "ignoto"
        for c in p.get("config", []):
            if "model_reasoning_effort" in c:
                sforzo = c.split("=", 1)[1].strip('"')
        if motore != "codex" and modello and modello != "predefinito del config":
            motore = modello
        return (motore, sforzo, p["vista"], p["rilievo"],
                "parametri.json" if "motore" in p
                else "parametri.json, motore dedotto")
    if etichetta in LEGGENDA:
        return ("codex",) + LEGGENDA[etichetta] + ("dichiarato a mano",)
    return "?", "?", "?", "?", "ignoto"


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
    # Gli sbagli si contano separati per motore. Sommarli su famiglie diverse
    # produrrebbe un numero che non appartiene a nessuna delle due, ed e'
    # esattamente il confronto che questa tabella esiste per rendere leggibile.
    sbagli, corse_per_motore = {}, {}
    righe = []

    for path in sorted(ROOT.glob("risposte-*.json")):
        etichetta = path.name[len("risposte-"):-len(".json")]
        esito, errore = valuta(scorer.leggi_json(path), gold)
        if errore:
            righe.append((etichetta, None, errore))
            continue
        p = parametri(etichetta)
        motore = p[0]
        conto = sbagli.setdefault(motore, {c: 0 for c in validi})
        corse_per_motore[motore] = corse_per_motore.get(motore, 0) + 1
        for case_id, v in esito["per_caso"].items():
            if not v["giusto"]:
                conto[case_id] += 1
        righe.append((etichetta, p, (esito, per_taglia(esito, gold))))

    print("%-40s %-17s %-7s %-10s %-10s %-9s %s" % (
        "corsa", "motore", "sforzo", "vista", "rilievo", "casi", "esito"))
    print("-" * 118)
    for etichetta, p, dato in righe:
        if p is None:
            print("%-40s NON VALIDA: %s" % (etichetta, dato))
            continue
        esito, taglie = dato
        dettaglio = " ".join("%s %d/%d" % (t, g, n)
                             for t, (g, n) in sorted(taglie.items()))
        print("%-40s %-17s %-7s %-10s %-10s %-9d %d/%d (%.2f)   %s" % (
            etichetta, p[0], p[1], p[2], p[3], esito["casi_valutati"],
            esito["giusti"], esito["casi_valutati"], esito["accuratezza"],
            dettaglio))

    print("-" * 118)
    pavimento = scorer.pavimento_posizionale(gold)
    print("pavimento posizionale sul dataset attuale (%d casi): %.2f"
          % (len(validi), pavimento["accuratezza"]))

    # Stampato qui e non sepolto in un file di esito: chi esegue questo comando
    # vede una colonna di accuratezze incolonnate, e incolonnate vuol dire
    # confrontabili. Non lo sono.
    print("""
ATTENZIONE. Le accuratezze di motori diversi non si confrontano fra loro.
Ogni motore gira a un regime di ragionamento suo, che la colonna sforzo
dichiara: codex ad alto, i modelli locali a none perche' il provider rifiuta i
parametri di ragionamento, e ignoto vuol dire che nessuno lo ha impostato.
Due righe con motore diverso differiscono anche per l'harness che le ha
prodotte. I confronti che reggono stanno **dentro** un solo motore, fra le sue
condizioni di ingresso, ed e' quello che questa prova misura.""")

    for motore in sorted(sbagli):
        print("\nSbagli per caso, motore %s, su %d corse che lo comprendevano:"
              % (motore, corse_per_motore[motore]))
        for case_id in sorted(validi):
            print("  %-32s %-9s %d" % (
                case_id, gold[case_id].get("taglia", "piccola"),
                sbagli[motore][case_id]))

    fonti = [(e, p[4]) for e, p, _ in righe if p and p[4] != "parametri.json"]
    if fonti:
        # Le corse con il motore dedotto si riassumono in una riga invece di
        # elencarle: sono tante, la ragione e' la stessa per tutte, e ventuno
        # righe identiche nasconderebbero le poche fonti davvero diverse.
        dedotti = [e for e, f in fonti if f.endswith("motore dedotto")]
        altri = [(e, f) for e, f in fonti if not f.endswith("motore dedotto")]
        print("\nParametri presi da:")
        for etichetta, fonte in altri:
            print("  %-38s %s" % (etichetta, fonte))
        if dedotti:
            print("  %d corse hanno parametri.json senza il campo motore: "
                  "dedotto codex," % len(dedotti))
            print("  %-38s sono tutte anteriori al secondo motore" % "")
    return 0


if __name__ == "__main__":
    sys.exit(main())
