def read_config(raw):
    return {
        "retries": raw.get("retries", 3),
        "timeout": raw.get("timeout", 30),
        "verbose": raw.get("verbose", False),
        "prefix": raw.get("prefix", ""),
    }


def backoff(cfg):
    return [2 ** i for i in range(cfg["retries"])]


def label(cfg, name):
    return cfg["prefix"] + name


def describe(cfg):
    return "retries=%d prefix=%r" % (cfg["retries"], cfg["prefix"])


def should_wait(cfg):
    return cfg["timeout"] > 0


def connect(raw):
    cfg = read_config(raw)
    if should_wait(cfg):
        return "waiting %d" % cfg["timeout"]
    return "immediate"
