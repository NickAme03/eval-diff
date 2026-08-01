HANDLERS = {
    "text": "_as_text",
    "json": "_as_table",
}


def _as_text(value):
    return str(value).strip()


def _as_table(value):
    return " | ".join(value.keys())


def known_kinds():
    return sorted(HANDLERS.keys())


def pick(kind):
    return HANDLERS.get(kind) or "_as_text"


def render(value, kind="text"):
    name = pick(kind)
    return globals()[name](value)


def render_all(values, kind="text"):
    return [render(valore, kind) for valore in values]
