from konfusio.cache import get_cached, set_cache
from konfusio.registry_router import check_registry
from konfusio.registries import npm
from konfusio.risk import looks_internal


def _scope_claimed(scope):
    cached = get_cached(scope, "npm-scope")
    if cached != "miss":
        return cached
    result = npm.scope_claimed(scope)
    set_cache(scope, "npm-scope", result)
    return result


def is_confusable(pkg, ecosystem):
    if check_registry(pkg, ecosystem) is not False:
        return False
    if ecosystem == "npm" and pkg.startswith("@"):
        return not _scope_claimed(pkg.split("/", 1)[0])
    name = pkg.split(":", 1)[1] if ecosystem == "maven" and ":" in pkg else pkg
    if len(name) < 3:
        return False
    return looks_internal(pkg)
