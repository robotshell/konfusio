from .base import probe


def exists(pkg):
    return probe(f"https://rubygems.org/api/v1/gems/{pkg}.json")
