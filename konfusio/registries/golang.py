from .base import probe


def _escape(module):
    return "".join("!" + c.lower() if c.isupper() else c for c in module)


def exists(pkg):
    return probe(f"https://proxy.golang.org/{_escape(pkg)}/@v/list")
