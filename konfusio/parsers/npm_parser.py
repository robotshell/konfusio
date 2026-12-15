import re


def parse_nuget(content):
    packages = set(re.findall(r'<PackageReference\s+Include="([^"]+)"', content))
    packages.update(re.findall(r'<package\s+id="([^"]+)"', content))
    return packages
