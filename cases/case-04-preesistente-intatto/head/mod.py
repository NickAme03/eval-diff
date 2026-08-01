def apply_discount(price, pct):
    return price - price * pct / 100


def receipt(price, pct):
    return "EUR %.2f" % apply_discount(price, pct)
