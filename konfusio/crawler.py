from urllib.parse import urljoin, urlparse

import requests

from konfusio import httpclient

KNOWN_MANIFESTS = [
    "package.json", "package-lock.json", "composer.json", "requirements.txt",
    "pom.xml", "go.mod", "Gemfile", "packages.config",
]


def crawl(base_url):
    discovered = set()
    try:
        from bs4 import BeautifulSoup
        r = httpclient.get(base_url)
        soup = BeautifulSoup(r.text, "html.parser")
        for script in soup.find_all("script"):
            src = script.get("src")
            if src:
                discovered.add(urljoin(base_url, src))
    except requests.RequestException:
        pass

    parsed = urlparse(base_url)
    root = f"{parsed.scheme}://{parsed.netloc}/"
    for manifest in KNOWN_MANIFESTS:
        discovered.add(urljoin(root, manifest))
    return list(discovered)
