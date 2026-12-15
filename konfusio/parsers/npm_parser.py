import json


def parse_npm_manifest(content):
    try:
        data = json.loads(content)
    except ValueError:
        return set()
    packages = set()
    if isinstance(data, dict):
        for key in ("dependencies", "devDependencies", "peerDependencies", "optionalDependencies"):
            section = data.get(key)
            if isinstance(section, dict):
                packages.update(section.keys())
    return packages
