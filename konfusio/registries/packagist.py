from .base import probe


def exists(pkg):
    return probe(f"https://repo.packagist.org/p2/{pkg.lower()}.json")
