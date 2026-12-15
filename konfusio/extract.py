import base64
import json
import re
from urllib.parse import urljoin

from konfusio.parsers.js_parser import parse_js

NODE_MODULES_RE = re.compile(r'node_modules/((?:@[\w.-]+/)?[\w][\w.-]*)')
SOURCEMAP_RE = re.compile(r'[#@]\s*sourceMappingURL=([^\s"\'*]+)')


def _root(spec):
    spec = spec.strip().strip("'\"")
    if not spec or spec.startswith((".", "/", "http:", "https:", "node:")):
        return None
    if spec.startswith("@"):
        parts = spec.split("/")
        return "/".join(parts[:2]) if len(parts) >= 2 else None
    return spec.split("/")[0]


def _from_node_modules(text):
    return {r for r in (_root(m) for m in NODE_MODULES_RE.findall(text)) if r}


def _parse_sourcemap(raw):
    try:
        data = json.loads(raw)
    except ValueError:
        return set()
    packages = set()
    for src in data.get("sources", []):
        packages |= _from_node_modules(src)
    return packages


def _from_sourcemap(url, content, fetch):
    match = SOURCEMAP_RE.search(content)
    candidates = []
    if match:
        ref = match.group(1).strip()
        if ref.startswith("data:"):
            try:
                payload = ref.split(",", 1)[1]
                return _parse_sourcemap(base64.b64decode(payload).decode("utf-8", "replace"))
            except (ValueError, IndexError):
                return set()
        candidates.append(urljoin(url, ref))
    candidates.append(url + ".map")
    for candidate in candidates:
        raw = fetch(candidate)
        if raw:
            packages = _parse_sourcemap(raw)
            if packages:
                return packages
    return set()


def extract_js_packages(url, content, fetch):
    packages = {_root(p) for p in parse_js(content)}
    packages |= _from_node_modules(content)
    packages |= _from_sourcemap(url, content, fetch)
    return {p for p in packages if p}
