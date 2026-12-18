import threading

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"

_settings = {"timeout": 10, "verify": True, "proxies": None}
_local = threading.local()


def configure(timeout=None, proxy=None, insecure=False):
    if timeout is not None:
        _settings["timeout"] = timeout
    if proxy:
        _settings["proxies"] = {"http": proxy, "https": proxy}
    if insecure:
        _settings["verify"] = False


def _session():
    session = getattr(_local, "session", None)
    if session is None:
        session = requests.Session()
        session.headers["User-Agent"] = UA
        retry = Retry(
            total=None, connect=0, read=0, status=2, backoff_factor=0.6,
            status_forcelist=(429, 500, 502, 503, 504),
            allowed_methods=("GET",),
        )
        adapter = HTTPAdapter(max_retries=retry, pool_maxsize=20)
        session.mount("https://", adapter)
        session.mount("http://", adapter)
        _local.session = session
    return session


def get(url, **kwargs):
    kwargs.setdefault("timeout", _settings["timeout"])
    kwargs.setdefault("verify", _settings["verify"])
    if _settings["proxies"]:
        kwargs.setdefault("proxies", _settings["proxies"])
    return _session().get(url, **kwargs)
