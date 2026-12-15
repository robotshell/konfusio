from .base import probe


def exists(pkg):
    if ":" not in pkg:
        return None
    group, artifact = pkg.split(":", 1)
    group_path = group.replace(".", "/")
    return probe(f"https://repo1.maven.org/maven2/{group_path}/{artifact}/")
