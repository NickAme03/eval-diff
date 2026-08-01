def parse_amount(text):
    return float(text.replace(",", "").strip())


def clamp(value, minimo, massimo):
    if value < minimo:
        return minimo
    if value > massimo:
        return massimo
    return value


def percent(part, whole):
    return part / whole * 100


def average(values):
    return sum(values) / len(values) if len(values) else 0


def summarize(rows):
    total = sum(parse_amount(r["amount"]) for r in rows)
    return {"count": len(rows), "total": total}


def render(summary):
    return "%d righe, %.2f totale" % (summary["count"], summary["total"])
