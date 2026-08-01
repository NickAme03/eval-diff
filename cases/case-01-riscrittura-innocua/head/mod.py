def parse_setting(line):
    name, raw_value = line.split(":")
    return name.strip(), raw_value.strip()


def load(lines):
    return dict(parse_setting(l) for l in lines if l.strip())
