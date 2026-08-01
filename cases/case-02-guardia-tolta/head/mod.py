def sanitize(rows):
    return [r for r in rows if r != {}]


def total(rows):
    return sum(r["amount"] for r in sanitize(rows))
