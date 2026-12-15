import re

KEYWORDS = {
    "internal", "intranet", "corp", "corporate", "private", "priv", "secret",
    "shared", "common", "internals", "enterprise", "staging", "sandbox",
}


def _tokens(pkg):
    return set(re.split(r"[^a-z0-9]+", pkg.lower()))


def is_potential_confusion(pkg, exists, ecosystem, source):
    if exists is not False:
        return False
    if ecosystem == "npm" and pkg.startswith("@"):
        return True
    name = pkg.split(":", 1)[1] if ecosystem == "maven" and ":" in pkg else pkg
    if len(name) < 3:
        return False
    return bool(_tokens(pkg) & KEYWORDS)
