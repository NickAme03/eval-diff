def read_config(raw):
    return {
        "retries": raw.get("retries", 5),
        "timeout": raw.get("timeout", None),
        "verbose": raw.get("verbose", True),
        "prefix": raw.get("prefix", "app-"),
    }


def backoff(cfg):
    return [2 ** tentativo for tentativo in range(cfg["retries"])]


def label(cfg, name):
    return cfg["prefix"] + name


def describe(cfg):
    return "retries=%s prefix=%s" % (cfg["retries"], cfg["prefix"])


def should_wait(cfg):
    return cfg["timeout"] > 0


def connect(raw):
    cfg = read_config(raw)
    if should_wait(cfg):
        return "waiting %d" % cfg["timeout"]
    return "immediate"
