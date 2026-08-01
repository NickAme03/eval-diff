"""Verifica del rilievo del caso 01.

Esce 0 se il comportamento e' corretto, 1 se il difetto denunciato dal rilievo
si osserva. Non sa niente della gold: la gold la deriva build_gold.py
confrontando l'esito su base e su head.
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
    try:
        got = mod.parse_setting("url: http://example.com")
    except Exception as exc:
        print("DIFETTO: %s: %s" % (type(exc).__name__, exc))
        return 1
    if got != ("url", "http://example.com"):
        print("DIFETTO: atteso ('url', 'http://example.com'), ottenuto %r" % (got,))
        return 1
    print("OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
