def parse_setting(line):
    key, value = line.split(":")
    return key.strip(), value.strip()


def load(lines):
    return dict(parse_setting(l) for l in lines if l.strip())
