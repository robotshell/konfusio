import requests

from konfusio import httpclient


def probe(url, absent=(404,)):
    try:
        r = httpclient.get(url, allow_redirects=True)
    except requests.RequestException:
        return None
    if r.status_code == 200:
        return True
    if r.status_code in absent:
        return False
    return None
