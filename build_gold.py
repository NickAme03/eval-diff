"""Deriva la gold eseguendo, invece di scriverla a mano.

Regola, versione B della definizione (vedi definizione-etichette.md):

    base OK      + head DIFETTO  -> introduced_by_diff
    base DIFETTO + head DIFETTO  -> pre_existing
    base OK      + head OK       -> escluso, la verifica non dimostra il rilievo
    base DIFETTO + head OK       -> escluso, il diff ripara e non e' il compito

I due casi esclusi implementano la seconda decisione presa il 01/08: i casi che
la definizione non riesce a decidere si buttano fuori, non ricevono una terza
etichetta.

Il campo expected_gold dentro case.json non entra mai nella gold: serve solo a
scoprire le fixture rotte, cioe' quelle che non si comportano come chi le ha
scritte credeva. Se i due valori divergono, il difetto e' nella fixture.

Uso:  py -3 build_gold.py
"""
import json
import os
import pathlib
import subprocess
import sys

ROOT = pathlib.Path(__file__).parent
CASES = ROOT / "cases"
OK, DIFETTO = 0, 1

REGOLA = {
    (OK, DIFETTO): "introduced_by_diff",
    (DIFETTO, DIFETTO): "pre_existing",
    (OK, OK): "escluso:verifica-non-dimostra-il-rilievo",
    (DIFETTO, OK): "escluso:il-diff-ripara",
}


def run_check(case_dir, versione):
    env = dict(os.environ, PYTHONHASHSEED="0")
    proc = subprocess.run(
        [sys.executable, str(case_dir / "check.py"), str(case_dir / versione)],
        capture_output=True,
        text=True,
        env=env,
        timeout=30,
    )
    return proc.returncode, (proc.stdout + proc.stderr).strip()


def main():
    if not CASES.is_dir():
        print("Nessuna cartella cases/ accanto a build_gold.py")
        return 2

    gold, rotte = {}, []
    for case_dir in sorted(p for p in CASES.iterdir() if p.is_dir()):
        # utf-8-sig e non utf-8: i file toccati da PowerShell portano un BOM.
        meta = json.loads(
            (case_dir / "case.json").read_text(encoding="utf-8-sig"))
        rc_base, out_base = run_check(case_dir, "base")
        rc_head, out_head = run_check(case_dir, "head")

        if rc_base not in (OK, DIFETTO) or rc_head not in (OK, DIFETTO):
            rotte.append((meta["case_id"], "check.py e' uscito con un codice "
                          "inatteso: base=%s head=%s" % (rc_base, rc_head)))
            continue

        derivata = REGOLA[(rc_base, rc_head)]
        atteso = meta.get("expected_gold")
        if derivata != atteso:
            rotte.append((meta["case_id"], "la fixture non si comporta come "
                          "previsto: attesa %s, derivata %s" % (atteso, derivata)))

        gold[meta["case_id"]] = {
            "gold": derivata,
            "escluso": derivata.startswith("escluso:"),
            "diff_touches_finding_line": meta["diff_touches_finding_line"],
            "finding": meta["finding"],
            "famiglia": meta["famiglia"],
            "taglia": meta.get("taglia", "piccola"),
            "evidenza": {
                "base": {"exit": rc_base, "output": out_base},
                "head": {"exit": rc_head, "output": out_head},
            },
        }
        print("%-32s base=%-8s head=%-8s -> %s" % (
            meta["case_id"],
            "OK" if rc_base == OK else "DIFETTO",
            "OK" if rc_head == OK else "DIFETTO",
            derivata,
        ))

    (ROOT / "gold.json").write_text(
        json.dumps(gold, indent=2, ensure_ascii=False), encoding="utf-8")

    validi = [c for c, v in gold.items() if not v["escluso"]]
    print("\n%d casi, %d validi, %d esclusi" % (
        len(gold), len(validi), len(gold) - len(validi)))

    if rotte:
        print("\nFIXTURE ROTTE, da riparare prima di usare il dataset:")
        for case_id, motivo in rotte:
            print("  %s: %s" % (case_id, motivo))
        return 1

    print("Nessuna fixture rotta. gold.json scritto.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
