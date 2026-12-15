from konfusio.parsers.js_parser import parse_js
from konfusio.parsers.npm_parser import parse_npm_manifest
from konfusio.parsers.composer_parser import parse_composer
from konfusio.parsers.requirements_parser import parse_requirements
from konfusio.parsers.maven_parser import parse_maven
from konfusio.parsers.go_parser import parse_go_mod
from konfusio.parsers.gem_parser import parse_gemfile
from konfusio.parsers.nuget_parser import parse_nuget

RULES = [
    (("package.json", "package-lock.json"), "npm", parse_npm_manifest),
    (("composer.json",), "packagist", parse_composer),
    (("requirements.txt",), "pypi", parse_requirements),
    (("pom.xml",), "maven", parse_maven),
    (("go.mod",), "golang", parse_go_mod),
    (("Gemfile",), "rubygems", parse_gemfile),
    ((".csproj", "packages.config"), "nuget", parse_nuget),
]


def detect_ecosystem(url, content):
    name = url.split("?")[0].rstrip("/")
    if name.endswith(".js"):
        return "npm", parse_js
    for suffixes, ecosystem, parser in RULES:
        if name.endswith(suffixes):
            return ecosystem, parser
    return None, None
