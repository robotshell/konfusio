import re

PATTERNS = [
    r'import\s+.*?\s+from\s+[\'"]([^\'"]+)[\'"]',
    r'require\(\s*[\'"]([^\'"]+)[\'"]\s*\)',
    r'import\(\s*[\'"]([^\'"]+)[\'"]\s*\)',
]


def _root(spec):
    if spec.startswith("@"):
        return "/".join(spec.split("/")[:2])
    return spec.split("/")[0]


def parse_js(content):
    packages = set()
    for pattern in PATTERNS:
        for match in re.findall(pattern, content):
            spec = match.strip()
            if spec.startswith((".", "/")) or spec.startswith(("http:", "https:", "node:")):
                continue
            packages.add(_root(spec))
    return packages
import re

IMPORT_REGEX = [
    r'import\s+.*?\s+from\s+[\'"]([^\'"]+)[\'"]',
    r'require\([\'"]([^\'"]+)[\'"]\)',
    r'import\([\'"]([^\'"]+)[\'"]\)'
]

def parse_js(content):
    packages = set()

    for pattern in IMPORT_REGEX:
        matches = re.findall(pattern, content)
        for m in matches:
            m = m.strip()

            # Exclude local/relative paths only
            if m.startswith((".", "/")):
                continue

            packages.add(m)

    return packages
