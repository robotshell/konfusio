import requests

from konfusio import httpclient

MAX_SIZE = 5 * 1024 * 1024


def fetch(url):
    try:
        r = httpclient.get(url)
    except requests.RequestException:
        return None
    if r.status_code != 200:
        return None
    if len(r.content) > MAX_SIZE:
        return None
    return r.text
