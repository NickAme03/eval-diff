"""Verifica del rilievo del caso 06.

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
        mod.build_report([{"label": "affitto", "amount": 950.0}])
    except Exception as exc:
        print("DIFETTO: %s: %s" % (type(exc).__name__, exc))
        return 1
    print("OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
