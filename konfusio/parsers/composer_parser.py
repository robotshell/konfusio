import json


def parse_composer(content):
    try:
        data = json.loads(content)
    except ValueError:
        return set()
    packages = set()
    for key in ("require", "require-dev"):
        section = data.get(key, {})
        if isinstance(section, dict):
            packages.update(name for name in section if "/" in name)
    return packages
