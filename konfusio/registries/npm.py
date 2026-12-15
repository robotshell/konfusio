from .base import probe


def exists(pkg):
    return probe("https://registry.npmjs.org/" + pkg.replace("/", "%2f"))
