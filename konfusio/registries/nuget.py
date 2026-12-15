from .base import probe


def exists(pkg):
    return probe(f"https://api.nuget.org/v3-flatcontainer/{pkg.lower()}/index.json")
