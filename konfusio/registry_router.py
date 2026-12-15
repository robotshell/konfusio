from konfusio.cache import get_cached, set_cache
from konfusio.registries import npm, pypi, packagist, maven, golang, rubygems, nuget

REGISTRIES = {
    "npm": npm.exists,
    "pypi": pypi.exists,
    "packagist": packagist.exists,
    "maven": maven.exists,
    "golang": golang.exists,
    "rubygems": rubygems.exists,
    "nuget": nuget.exists,
}


def check_registry(pkg, ecosystem):
    cached = get_cached(pkg, ecosystem)
    if cached != "miss":
        return cached
    lookup = REGISTRIES.get(ecosystem)
    result = lookup(pkg) if lookup else None
    set_cache(pkg, ecosystem, result)
    return result
