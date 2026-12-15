import re


def parse_gemfile(content):
    return set(re.findall(r"""gem\s+['"]([^'"]+)['"]""", content))
