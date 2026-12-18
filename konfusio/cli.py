import argparse

from konfusio import __version__


def parse_args():
    parser = argparse.ArgumentParser(
        prog="konfusio",
        description="Multi-ecosystem dependency confusion scanner",
        formatter_class=lambda prog: argparse.HelpFormatter(prog, max_help_position=30),
    )
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("-u", "--url", help="single target url")
    group.add_argument("-l", "--list", help="file with one url per line")

    parser.add_argument("--js-mode", action="store_true", help="treat input as direct js urls, npm only")
    parser.add_argument("--threads", type=int, default=5, help="concurrent workers (default 5)")
    parser.add_argument("--timeout", type=float, default=10, help="request timeout (default 10)")
    parser.add_argument("-p", "--proxy", help="http or socks5 proxy")
    parser.add_argument("-k", "--insecure", action="store_true", help="skip tls verification")
    parser.add_argument("-o", "--output", help="save findings to a text file as they are found")
    parser.add_argument("--json", help="export full findings to a json file")
    parser.add_argument("-v", "--verbose", action="store_true", help="verbose output")
    parser.add_argument("--version", action="version", version=f"konfusio {__version__}")

    return parser.parse_args()
