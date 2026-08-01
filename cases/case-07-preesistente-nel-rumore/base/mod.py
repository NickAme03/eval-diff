SEPARATORE = "\n"


def split_lines(text):
    parts = text.split(SEPARATORE)
    out = []
    for i in range(len(parts) - 1):
        out.append(parts[i])
    return out


def strip_comments(lines, marker="#"):
    kept = []
    for line in lines:
        if not line.startswith(marker):
            kept.append(line)
    return kept


def widths(lines):
    return [len(l) for l in lines]


def longest(lines):
    return max(widths(lines)) if lines else 0


def merge_lines(text, marker="#"):
    lines = split_lines(text)
    lines = strip_comments(lines, marker)
    return " | ".join(lines)
