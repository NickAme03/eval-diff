"""Verifica del rilievo del caso 05.

Esce 0 se il comportamento e' corretto, 1 se il difetto denunciato dal rilievo
si osserva. Usa interi piccoli e non stringhe: l'ordine di un set di stringhe
dipende dal seed di hashing del processo, quello di interi piccoli no, e una
gold che cambia a ogni esecuzione non e' una gold.
"""
import importlib.util
import pathlib
import sys


def load_mod(directory):
    path = pathlib.Path(directory) / "mod.py"
    spec = importlib.util.spec_from_file_location("mod", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def main():
    mod = load_mod(sys.argv[1])
    got = mod.unique([30, 10, 30, 20])
    if got != [30, 10, 20]:
        print("DIFETTO: atteso [30, 10, 20], ottenuto %r" % (got,))
        return 1
    print("OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
