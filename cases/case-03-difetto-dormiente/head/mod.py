def render(value, mode="short"):
    if mode == "short":
        return str(value)[:8]
    return _render_long(value)


def _render_long(value):
    return value.upper()


def summary(values):
    return [render(v, mode="long") for v in values]
