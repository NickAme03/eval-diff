HANDLERS = {
    "text": "_as_text",
    "json": "_as_text",
}


def _as_text(value):
    return str(value)


def _as_table(value):
    return " | ".join(value.keys())


def known_kinds():
    return sorted(HANDLERS)


def pick(kind):
    return HANDLERS.get(kind, "_as_text")


def render(value, kind="text"):
    name = pick(kind)
    return globals()[name](value)


def render_all(values, kind="text"):
    return [render(v, kind) for v in values]
