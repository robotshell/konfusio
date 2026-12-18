import warnings
from urllib.parse import urljoin, urlparse

import requests

from konfusio import httpclient

try:
    from bs4 import XMLParsedAsHTMLWarning
    warnings.filterwarnings("ignore", category=XMLParsedAsHTMLWarning)
except ImportError:
    pass

KNOWN_MANIFESTS = [
    "package.json", "package-lock.json", "composer.json", "requirements.txt",
    "pom.xml", "go.mod", "Gemfile", "packages.config",
]


def crawl(base_url):
    try:
        r = httpclient.get(base_url)
    except requests.RequestException:
        return []

    discovered = set()
    ctype = r.headers.get("Content-Type", "")
    if r.status_code == 200 and "html" in ctype.lower():
        try:
            from bs4 import BeautifulSoup
            soup = BeautifulSoup(r.text, "html.parser")
            for script in soup.find_all("script"):
                src = script.get("src")
                if src:
                    discovered.add(urljoin(base_url, src))
        except Exception:
            pass

    parsed = urlparse(base_url)
    root = f"{parsed.scheme}://{parsed.netloc}/"
    for manifest in KNOWN_MANIFESTS:
        discovered.add(urljoin(root, manifest))
    return list(discovered)
