SEPARATORE = "\n"


def split_lines(text):
    pezzi = text.split(SEPARATORE)
    out = []
    for indice in range(len(pezzi) - 1):
        out.append(pezzi[indice])
    return out


def strip_comments(lines, marker="#"):
    kept = []
    for line in lines:
        if not line.lstrip().startswith(marker):
            kept.append(line)
    return kept


def widths(lines):
    return [len(riga) for riga in lines]


def longest(lines):
    return max(widths(lines), default=0)


def merge_lines(text, marker="#"):
    lines = split_lines(text)
    lines = strip_comments(lines, marker)
    return " | ".join(l for l in lines)
