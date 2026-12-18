#!/usr/bin/env python3
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed

from tqdm import tqdm

from konfusio import __version__, httpclient
from konfusio.cli import parse_args
from konfusio.crawler import crawl
from konfusio.detector import detect_ecosystem
from konfusio.fetcher import fetch
from konfusio.extract import extract_js_packages
from konfusio.confusion import is_confusable
from konfusio.output import Sink, print_summary, export_json


def banner():
    print(
        f"\n  konfusio v{__version__}\n"
        f"  multi-ecosystem dependency confusion · github.com/robotshell\n",
        file=sys.stderr,
    )


def load_list(path):
    try:
        with open(path, encoding="utf-8") as fh:
            return [line.strip() for line in fh if line.strip()]
    except OSError as e:
        print(f"[x] can't read {path}: {e.strerror}", file=sys.stderr)
        sys.exit(1)


def log(verbose, msg):
    if verbose:
        print(f"[v] {msg}", file=sys.stderr)


def analyze_js(url, sink, verbose=False):
    content = fetch(url)
    if not content:
        return
    packages = extract_js_packages(url, content, fetch)
    log(verbose, f"{len(packages)} candidate packages in {url}")
    for pkg in packages:
        if is_confusable(pkg, "npm"):
            sink.add({"target": url, "package": pkg, "ecosystem": "npm", "source_file": url})


def analyze_target(target, sink, verbose):
    log(verbose, f"crawling {target}")
    files = crawl(target)
    log(verbose, f"{len(files)} candidate files at {target}")
    for file_url in files:
        content = fetch(file_url)
        if not content:
            continue
        ecosystem, parser = detect_ecosystem(file_url, content)
        if not ecosystem:
            continue
        packages = parser(content)
        log(verbose, f"{len(packages)} packages in {file_url}")
        for pkg in packages:
            if is_confusable(pkg, ecosystem):
                sink.add({"target": target, "package": pkg, "ecosystem": ecosystem, "source_file": file_url})


def run(worker, items, threads, desc):
    with ThreadPoolExecutor(max_workers=threads) as pool:
        futures = [pool.submit(worker, item) for item in items]
        for future in tqdm(as_completed(futures), total=len(futures), desc=desc):
            future.result()


def main():
    args = parse_args()
    banner()
    httpclient.configure(timeout=args.timeout, proxy=args.proxy, insecure=args.insecure)

    targets = [args.url] if args.url else load_list(args.list)
    sink = Sink(args.output)

    try:
        if args.js_mode:
            urls = list(dict.fromkeys(targets))
            run(lambda u: analyze_js(u, sink, args.verbose), urls, args.threads, "Analyzing JS files")
        else:
            run(lambda t: analyze_target(t, sink, args.verbose), targets, args.threads, "Scanning targets")
    except KeyboardInterrupt:
        print("\n[!] interrupted", file=sys.stderr)
    finally:
        sink.close()

    print_summary(sink.findings)
    if args.output and sink.findings:
        print(f"[*] saved to {args.output}", file=sys.stderr)
    if args.json:
        export_json(sink.findings, args.json)
        print(f"[*] results saved to {args.json}", file=sys.stderr)


if __name__ == "__main__":
    main()
