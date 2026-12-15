import threading

_cache = {}
_lock = threading.Lock()


def get_cached(pkg, ecosystem):
    with _lock:
        return _cache.get((ecosystem, pkg), "miss")


def set_cache(pkg, ecosystem, value):
    with _lock:
        _cache[(ecosystem, pkg)] = value
