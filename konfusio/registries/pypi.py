from .base import probe


def exists(pkg):
    return probe(f"https://pypi.org/pypi/{pkg}/json")
