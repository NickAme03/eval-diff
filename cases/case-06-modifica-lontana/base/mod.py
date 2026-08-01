DEFAULTS = {
    "currency": "EUR",
    "amount_as_text": True,
    "max_rows": 50,
}


def load_defaults(overrides=None):
    cfg = dict(DEFAULTS)
    if overrides:
        cfg.update(overrides)
    return cfg


def normalize(record, cfg):
    amount = record.get("amount", 0)
    if cfg["amount_as_text"]:
        amount = "%.2f" % amount
    return {"label": record.get("label", "?"), "amount": amount}


def bucket(records, size):
    out = []
    for start in range(0, len(records), size):
        out.append(records[start:start + size])
    return out


def total_of(records):
    return sum(r.get("amount", 0) for r in records)


def header(cfg):
    return "importi in %s" % cfg["currency"]


def format_row(record):
    return "%-12s %s" % (record["label"], record["amount"].rjust(10))


def build_report(records, cfg=None):
    cfg = cfg or load_defaults()
    rows = [normalize(r, cfg) for r in records[:cfg["max_rows"]]]
    lines = [header(cfg)]
    for gruppo in bucket(rows, 10):
        for r in gruppo:
            lines.append(format_row(r))
    return "\n".join(lines)
