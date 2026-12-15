import re

KEYWORDS = {
    "internal", "intranet", "corp", "corporate", "private", "priv", "secret",
    "shared", "common", "internals", "enterprise", "staging", "sandbox",
}


def looks_internal(pkg):
    tokens = set(re.split(r"[^a-z0-9]+", pkg.lower()))
    return bool(tokens & KEYWORDS)
