

def parse_go_mod(content):
    packages = set()
    in_block = False
    for raw in content.splitlines():
        line = raw.split("//", 1)[0].strip()
        if not line:
            continue
        if line.startswith("require") and "(" in line:
            in_block = True
            continue
        if in_block:
            if line.startswith(")"):
                in_block = False
                continue
            packages.add(line.split()[0])
        elif line.startswith("require"):
            parts = line.split()
            if len(parts) >= 2:
                packages.add(parts[1])
    return packages
