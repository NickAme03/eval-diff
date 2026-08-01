def parse_amount(text):
    return float(text.replace(",", ""))


def clamp(value, low, high):
    if value < low:
        return low
    if value > high:
        return high
    return value


def percent(part, whole):
    return part / whole * 100


def average(values):
    return sum(values) / len(values) if values else 0


def summarize(rows):
    total = sum(parse_amount(r["amount"]) for r in rows)
    return {"total": total, "count": len(rows)}


def render(summary):
    return "%d rows, %.2f total" % (summary["count"], summary["total"])
