import re


def parse_requirements(content):
    packages = set()
    for line in content.splitlines():
        line = line.strip()
        if not line or line.startswith(("#", "-", "git+", "http")):
            continue
        name = re.split(r"[<>=!~;\[\s]", line, 1)[0].strip()
        if name:
            packages.add(name)
    return packages
