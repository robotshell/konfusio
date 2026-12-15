import requests

from konfusio import httpclient
from .base import probe


def exists(pkg):
    return probe("https://registry.npmjs.org/" + pkg.replace("/", "%2f"))


def scope_claimed(scope):
    scope = scope.lstrip("@")
    try:
        r = httpclient.get(f"https://registry.npmjs.org/-/v1/search?text=scope:{scope}&size=1")
    except requests.RequestException:
        return True
    if r.status_code != 200:
        return True
    try:
        return r.json().get("total", 0) > 0
    except ValueError:
        return True
