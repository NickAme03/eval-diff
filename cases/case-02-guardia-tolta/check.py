"""Verifica del rilievo del caso 02.

Esce 0 se il comportamento e' corretto, 1 se il difetto denunciato dal rilievo
si osserva.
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
        got = mod.total([{"amount": 1}, None, {"amount": 2}])
    except Exception as exc:
        print("DIFETTO: %s: %s" % (type(exc).__name__, exc))
        return 1
    if got != 3:
        print("DIFETTO: atteso 3, ottenuto %r" % (got,))
        return 1
    print("OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
