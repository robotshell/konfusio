import re


def parse_maven(content):
    packages = set()
    for group, artifact in re.findall(
        r"<groupId>(.*?)</groupId>\s*<artifactId>(.*?)</artifactId>", content, re.DOTALL
    ):
        packages.add(f"{group.strip()}:{artifact.strip()}")
    return packages
