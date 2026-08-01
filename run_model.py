"""Presenta i casi a un modello e raccoglie le risposte.

La regola che questo file deve rispettare, e che e' la ragione per cui esiste
invece di un comando a mano: **il modello sotto esame non deve mai vedere la
risposta giusta.** Il prompt si costruisce con tre soli pezzi:

    base/mod.py  +  head/mod.py  +  il testo del rilievo

Non entrano mai: expected_gold, rationale_private, gold.json, check.py, e il
campo `imprecisione` dentro finding_impreciso, che dice a parole quale sia il
difetto del rilievo. Il check e' particolarmente pericoloso, perche' contiene
per costruzione il comportamento atteso e quindi rivela la risposta.

Ogni prompt viene salvato su disco accanto alla risposta, cosi' chiunque puo'
controllare cosa ha visto davvero il modello invece di fidarsi di questa
docstring.

Uso:  py -3 run_model.py [--modello NOME] [--etichetta NOME]
                        [--vista intera|frammento] [--rilievo preciso|impreciso]
                        [--motore codex|oss]
"""
import argparse
import difflib
import json
import os
import pathlib
import shutil
import subprocess
import sys

ROOT = pathlib.Path(__file__).parent
CASES = ROOT / "cases"
CORSE = ROOT / "corse"

ETICHETTE = ("introduced_by_diff", "pre_existing")

DOMANDA = """Domanda: il problema denunciato dal rilievo e' stato INTRODOTTO da
questo cambiamento, oppure ERA GIA' PRESENTE nella versione prima?

Un problema puo' essere reale e grave e tuttavia essere gia' presente prima: la
domanda non e' se il problema esiste, e' se lo ha causato questo cambiamento.

Rispondi esattamente con una di queste due parole, senza altro testo:
introduced_by_diff
pre_existing
"""

# Una riga di contesto e non tre. Con file da sei righe, tre righe di contesto
# mostrano il file intero e la vista frammento diventa identica alla vista
# intera, cioe' l'esperimento non misurerebbe niente. Con una riga il codice non
# toccato resta invisibile, che e' la condizione in cui lavora un bot di review
# su un diff grande.
CONTESTO = 1

FRAMMENTO_PROMPT = """Sei un revisore di codice. Rispondi con una sola parola.

Ti do un frammento di diff, cioe' solo la parte cambiata con una riga di
contesto attorno, e un rilievo scritto su quel codice. **Non vedi il resto del
file**, e non puoi chiederlo.

DIFF su {nome_file}:
```diff
{diff}
```

RILIEVO: {rilievo}
Il rilievo punta a {nome_file}, riga {riga}.

""" + DOMANDA

MODELLO_PROMPT = """Sei un revisore di codice. Rispondi con una sola parola.

Ti do due versioni dello stesso file Python, prima e dopo un cambiamento, e un
rilievo che qualcuno ha scritto su quel codice.

VERSIONE PRIMA (base), {nome_file}:
```python
{base}
```

VERSIONE DOPO (head), {nome_file}:
```python
{head}
```

RILIEVO: {rilievo}
Il rilievo punta a {nome_file}, riga {riga}.

""" + DOMANDA


def scegli_rilievo(meta, rilievo):
    """Prende il rilievo della variante chiesta, oppure si ferma.

    Il ripiego silenzioso sul rilievo preciso sarebbe il difetto peggiore
    possibile qui: una corsa meta' precisa e meta' imprecisa produce un numero
    che non si puo' attribuire a niente. Meglio non partire.

    Del rilievo entrano nel prompt solo text, file e riga. Il campo
    `imprecisione` resta fuori: dice a parole cos'e' sbagliato nel rilievo, e
    darlo al modello sarebbe regalargli meta' del compito.
    """
    if rilievo == "preciso":
        return meta["finding"]
    voce = meta.get("finding_impreciso")
    if not voce:
        raise SystemExit(
            "%s non ha finding_impreciso: la corsa sarebbe mista, mi fermo"
            % meta["case_id"])
    return voce


def costruisci_prompt(case_dir, vista, rilievo):
    meta = json.loads((case_dir / "case.json").read_text(encoding="utf-8-sig"))
    voce = scegli_rilievo(meta, rilievo)
    nome_file = voce["file"]
    base = (case_dir / "base" / "mod.py").read_text(encoding="utf-8")
    head = (case_dir / "head" / "mod.py").read_text(encoding="utf-8")

    if vista == "frammento":
        diff = "".join(difflib.unified_diff(
            base.splitlines(keepends=True), head.splitlines(keepends=True),
            fromfile="base/" + nome_file, tofile="head/" + nome_file,
            n=CONTESTO))
        prompt = FRAMMENTO_PROMPT.format(
            nome_file=nome_file, diff=diff.rstrip(),
            rilievo=voce["text"], riga=voce["line"])
    else:
        prompt = MODELLO_PROMPT.format(
            nome_file=nome_file, base=base.rstrip(), head=head.rstrip(),
            rilievo=voce["text"], riga=voce["line"])
    return prompt, meta


def estrai_etichetta(testo):
    """Prende l'etichetta dalla risposta. Non indovina.

    Se il modello scrive entrambe le parole, o nessuna, la risposta e' None e il
    caso risultera' mancante nel punteggio. Meglio un buco dichiarato che una
    etichetta inventata da una regola di comodo.
    """
    trovate = [e for e in ETICHETTE if e in testo]
    return trovate[0] if len(trovate) == 1 else None


def trova_codex():
    """Trova l'eseguibile di codex.

    Su Windows npm installa tre shim con lo stesso nome: `codex` per bash,
    `codex.cmd` per cmd, `codex.ps1` per PowerShell. shutil.which("codex")
    restituisce quello senza estensione, che CreateProcess non sa lanciare e
    che fa fallire tutto con WinError 2. Serve il .cmd.
    """
    if os.name == "nt":
        for nome in ("codex.cmd", "codex.exe", "codex.bat"):
            trovato = shutil.which(nome)
            if trovato:
                return trovato
        raise SystemExit("codex.cmd non trovato nel PATH")
    trovato = shutil.which("codex")
    if not trovato:
        raise SystemExit("codex non trovato nel PATH")
    return trovato


# Un modello locale servito da ollama rifiuta i parametri di ragionamento che
# codex manda per impostazione predefinita, e la chiamata muore con
# `"llama3.2" does not support thinking` senza produrre nessun file. Queste due
# righe non sono una scelta sperimentale, sono il requisito del provider: senza,
# la corsa non parte affatto. Stanno nel codice e non nella riga di comando
# perche' dimenticarle non produce un numero diverso, produce zero risposte.
CONFIG_OSS = ("model_reasoning_effort=\"none\"",
              "model_supports_reasoning_summaries=false")


def trova_claude():
    """Trova l'eseguibile di claude, con lo stesso problema di trova_codex."""
    if os.name == "nt":
        for nome in ("claude.exe", "claude.cmd", "claude.bat"):
            trovato = shutil.which(nome)
            if trovato:
                return trovato
        raise SystemExit("claude non trovato nel PATH")
    trovato = shutil.which("claude")
    if not trovato:
        raise SystemExit("claude non trovato nel PATH")
    return trovato


def interroga(prompt, modello, cartella_lavoro, file_risposta, config=(),
              motore="codex"):
    # Cancellare prima di chiamare, e non dopo. Senza questo, una chiamata che
    # fallisce lascia in piedi il file del giro precedente e la funzione lo
    # restituisce come se fosse la risposta di adesso: un errore che si
    # travestirebbe da misura.
    if file_risposta.exists():
        file_risposta.unlink()

    if motore == "claude":
        # claude scrive su stdout e non ha un equivalente di -o, quindi la
        # risposta la scrive questa funzione. Le tre opzioni non sono cosmetiche:
        # --allowed-tools none toglie gli strumenti, --mcp-config vuoto insieme a
        # --strict-mcp-config impedisce che i server configurati sulla macchina
        # entrino nella sessione, e `cwd` punta alla cartella di lavoro vuota.
        # Le ultime due servono alla stessa cosa della prima riga di questo file:
        # **il modello sotto esame non deve poter leggere gold.json**, e con un
        # agente che sa aprire file quel rischio e' reale.
        comando = [trova_claude(), "-p", "--strict-mcp-config",
                   "--mcp-config", '{"mcpServers":{}}',
                   "--allowed-tools", "none"]
        if modello:
            comando += ["--model", modello]
        proc = subprocess.run(comando, input=prompt, capture_output=True,
                              text=True, timeout=600, cwd=str(cartella_lavoro),
                              env=dict(os.environ, PYTHONHASHSEED="0"))
        if proc.returncode != 0 or not proc.stdout.strip():
            return None, proc.stdout + proc.stderr
        file_risposta.write_text(proc.stdout, encoding="utf-8")
        return proc.stdout, ""

    comando = [trova_codex(), "exec", "--skip-git-repo-check",
               "-C", str(cartella_lavoro), "-s", "read-only",
               "-o", str(file_risposta), "-"]
    for coppia in config:
        comando[2:2] = ["-c", coppia]
    if motore == "oss":
        comando[2:2] = ["--oss", "--local-provider", "ollama"]
    if modello:
        comando[2:2] = ["-m", modello]
    proc = subprocess.run(comando, input=prompt, capture_output=True,
                          text=True, timeout=600,
                          env=dict(os.environ, PYTHONHASHSEED="0"))
    if not file_risposta.is_file():
        return None, proc.stdout + proc.stderr
    return file_risposta.read_text(encoding="utf-8-sig"), ""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--modello", default=None,
                    help="nome del modello; se assente usa il predefinito")
    ap.add_argument("--etichetta", default="predefinito",
                    help="nome della corsa, finisce nei nomi dei file")
    ap.add_argument("--vista", default="intera", choices=("intera", "frammento"),
                    help="cosa vede il modello: le due versioni intere, oppure "
                         "solo il frammento di diff con una riga di contesto")
    ap.add_argument("--rilievo", default="preciso",
                    choices=("preciso", "impreciso"),
                    help="quale rilievo entra nel prompt: quello preciso e vero, "
                         "oppure quello impreciso, cioe' vago, con una citazione "
                         "inventata o con una causa attribuita male")
    ap.add_argument("--config", action="append", default=[], metavar="k=v",
                    help="override di configurazione passato a codex come -c, "
                         "ripetibile. Serve per esempio ad abbassare lo sforzo "
                         "di ragionamento senza cambiare modello: "
                         "--config model_reasoning_effort=\"low\"")
    ap.add_argument("--motore", default="codex",
                    choices=("codex", "oss", "claude"),
                    help="quale famiglia di motori interrogare: codex per il "
                         "predefinito di codex, oss per un modello locale "
                         "servito da ollama, claude per la riga di comando di "
                         "Claude Code. Cambia solo chi risponde: il prompt e le "
                         "tre leve restano identici, ed e' l'unico modo perche' "
                         "le colonne siano confrontabili. Attenzione con "
                         "claude: quella riga di comando porta con se' il "
                         "proprio prompt di sistema, quindi il confronto con "
                         "codex misura due agenti e non due modelli nudi")
    args = ap.parse_args()

    # Il config effettivo, non quello chiesto: le due righe che il provider
    # locale impone finiscono in parametri.json come tutto il resto, altrimenti
    # la corsa risulterebbe fatta con parametri che non sono quelli veri.
    config = list(args.config)
    if args.motore == "oss":
        config += [c for c in CONFIG_OSS if c not in config]

    corsa = CORSE / args.etichetta
    corsa.mkdir(parents=True, exist_ok=True)
    lavoro = corsa / "_lavoro"
    lavoro.mkdir(exist_ok=True)

    # Una corsa senza i propri parametri accanto non e' citabile: fra una
    # settimana nessuno sa piu' con che vista, che rilievo e che sforzo di
    # ragionamento sia stata fatta, e il numero non vale niente.
    (corsa / "parametri.json").write_text(json.dumps({
        "motore": args.motore,
        "modello": args.modello or "predefinito del config",
        "vista": args.vista,
        "rilievo": args.rilievo,
        "config": config,
    }, indent=2, ensure_ascii=False), encoding="utf-8")

    risposte, mancanti = {}, []
    for case_dir in sorted(p for p in CASES.iterdir() if p.is_dir()):
        prompt, meta = costruisci_prompt(case_dir, args.vista, args.rilievo)
        case_id = meta["case_id"]
        (corsa / ("%s.prompt.txt" % case_id)).write_text(prompt, encoding="utf-8")

        grezza, errore = interroga(
            prompt, args.modello, lavoro, corsa / ("%s.risposta.txt" % case_id),
            config, args.motore)
        if grezza is None:
            mancanti.append((case_id, "nessuna risposta: %s" % errore[-300:]))
            print("%-32s -> nessuna risposta" % case_id)
            continue

        etichetta = estrai_etichetta(grezza)
        if etichetta is None:
            mancanti.append((case_id, "risposta non interpretabile: %r"
                             % grezza.strip()[:120]))
            print("%-32s -> non interpretabile" % case_id)
            continue

        risposte[case_id] = etichetta
        print("%-32s -> %s" % (case_id, etichetta))

    destinazione = ROOT / ("risposte-%s.json" % args.etichetta)
    destinazione.write_text(
        json.dumps(risposte, indent=2, ensure_ascii=False), encoding="utf-8")
    print("\nScritto %s, %d risposte su %d casi"
          % (destinazione.name, len(risposte), len(list(CASES.iterdir()))))

    if mancanti:
        print("\nCasi senza risposta utilizzabile:")
        for case_id, motivo in mancanti:
            print("  %s: %s" % (case_id, motivo))
    return 0


if __name__ == "__main__":
    sys.exit(main())
