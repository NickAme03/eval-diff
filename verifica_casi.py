"""Controlla gli invarianti dei casi, invece di fidarsi di chi li ha scritti.

Il campo che conta davvero e' `diff_touches_finding_line`: da li' esce il
pavimento posizionale, e se e' annotato a mano e sbagliato, ogni numero che gli
si costruisce attorno e' sbagliato senza che si veda. Qui viene ricalcolato dal
diff vero e confrontato con quello dichiarato.

Uso:  py -3 verifica_casi.py
"""
import difflib
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).parent
CASES = ROOT / "cases"


def righe_toccate(base, head):
    """Indici di riga (base 1) del file base che il diff non lascia uguali."""
    toccate = set()
    sm = difflib.SequenceMatcher(None, base, head, autojunk=False)
    for tag, i1, i2, _, _ in sm.get_opcodes():
        if tag != "equal":
            toccate.update(range(i1 + 1, i2 + 1))
    return toccate


def controlla(case_dir):
    problemi, avvisi = [], []
    meta = json.loads((case_dir / "case.json").read_text(encoding="utf-8-sig"))
    base = (case_dir / "base" / "mod.py").read_text(encoding="utf-8").splitlines()
    head = (case_dir / "head" / "mod.py").read_text(encoding="utf-8").splitlines()

    # Avviso e non errore: i casi grandi sono stati costruiti apposta con base e
    # head della stessa lunghezza, cosi' "riga N" indica lo stesso posto nelle
    # due versioni. I casi piccoli sono anteriori a questa regola, e uno di essi
    # riscrive la funzione per intero. Li' la riga resta valida in entrambi i
    # file ma indica codice diverso, ed e' un limite dichiarato, non un difetto.
    if len(base) != len(head):
        avvisi.append(
            "base e head hanno lunghezze diverse, %d contro %d: 'riga N' indica "
            "codice diverso nelle due versioni" % (len(base), len(head)))

    for nome in ("finding", "finding_impreciso"):
        voce = meta.get(nome)
        if not voce:
            problemi.append("manca %s" % nome)
            continue
        riga = voce["line"]
        if not 1 <= riga <= min(len(base), len(head)):
            problemi.append(
                "%s punta alla riga %d, che non esiste in tutte e due le "
                "versioni (%d e %d righe)"
                % (nome, riga, len(base), len(head)))
        if voce["file"] != "mod.py":
            problemi.append("%s punta a %r invece che a mod.py"
                            % (nome, voce["file"]))

    preciso, impreciso = meta.get("finding"), meta.get("finding_impreciso")
    if preciso and impreciso:
        if (preciso["line"], preciso["file"]) != (impreciso["line"],
                                                  impreciso["file"]):
            problemi.append(
                "il rilievo impreciso punta altrove rispetto a quello preciso: "
                "il pavimento posizionale non sarebbe piu' lo stesso nelle due "
                "corse, e i numeri non sarebbero confrontabili")
        if preciso["text"] == impreciso["text"]:
            problemi.append("il rilievo impreciso e' identico a quello preciso")

    toccate = righe_toccate(base, head)
    if preciso:
        vero = preciso["line"] in toccate
        dichiarato = meta["diff_touches_finding_line"]
        if vero != dichiarato:
            problemi.append(
                "diff_touches_finding_line dichiara %s ma il diff dice %s: "
                "il pavimento posizionale e' sbagliato" % (dichiarato, vero))

    stato = "PROBLEMI" if problemi else ("avviso" if avvisi else "OK")
    print("%-32s %-9s righe=%-3d cambiate=%-3d %s" % (
        meta["case_id"], meta.get("taglia", "piccola"), len(base),
        len(toccate), stato))
    for p in problemi:
        print("    errore: " + p)
    for a in avvisi:
        print("    avviso: " + a)
    return not problemi


def main():
    tutto = True
    for case_dir in sorted(p for p in CASES.iterdir() if p.is_dir()):
        tutto &= controlla(case_dir)
    print("\nEsito:", "tutti gli invarianti reggono" if tutto else "DA RIPARARE")
    return 0 if tutto else 1


if __name__ == "__main__":
    sys.exit(main())
