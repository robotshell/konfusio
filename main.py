#!/usr/bin/env python3
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
from urllib.parse import urlparse

from tqdm import tqdm

from konfusio import __version__, httpclient
from konfusio.cli import parse_args
from konfusio.crawler import crawl
from konfusio.detector import detect_ecosystem
from konfusio.fetcher import fetch
from konfusio.extract import extract_js_packages
from konfusio.confusion import is_confusable
from konfusio.output import print_results, export_json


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


def analyze_js(url, verbose=False):
    content = fetch(url)
    if not content:
        return []
    packages = extract_js_packages(url, content, fetch)
    log(verbose, f"{len(packages)} candidate packages in {url}")
    return [
        {"target": url, "package": pkg, "ecosystem": "npm", "source_file": url}
        for pkg in packages if is_confusable(pkg, "npm")
    ]


def run_js_mode(urls, threads, verbose):
    findings = []
    urls = list(dict.fromkeys(urls))
    log(verbose, f"js mode, {len(urls)} files, {threads} threads")
    with ThreadPoolExecutor(max_workers=threads) as pool:
        futures = [pool.submit(analyze_js, u, verbose) for u in urls]
        for future in tqdm(as_completed(futures), total=len(futures), desc="Analyzing JS files"):
            findings.extend(future.result())
    return findings


def analyze_target(target, verbose):
    findings = []
    log(verbose, f"crawling {target}")
    files = crawl(target)
    log(verbose, f"{len(files)} candidate files at {target}")
    for file_url in tqdm(files, desc=f"Analyzing files ({urlparse(target).netloc})", leave=False):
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
                findings.append({"target": target, "package": pkg, "ecosystem": ecosystem, "source_file": file_url})
    return findings


def dedupe(findings):
    seen, unique = set(), []
    for f in findings:
        key = (f["ecosystem"], f["package"], f["source_file"])
        if key not in seen:
            seen.add(key)
            unique.append(f)
    return unique


def main():
    args = parse_args()
    banner()
    httpclient.configure(timeout=args.timeout, proxy=args.proxy, insecure=args.insecure)

    targets = [args.url] if args.url else load_list(args.list)
    findings = []

    try:
        if args.js_mode:
            findings = run_js_mode(targets, args.threads, args.verbose)
        else:
            for target in tqdm(targets, desc="Scanning targets"):
                findings.extend(analyze_target(target, args.verbose))
    except KeyboardInterrupt:
        print("\n[!] interrupted", file=sys.stderr)

    findings = dedupe(findings)
    print_results(findings)
    if args.json:
        export_json(findings, args.json)


if __name__ == "__main__":
    main()#!/usr/bin/env python3
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
from urllib.parse import urlparse

from tqdm import tqdm

from konfusio import __version__, httpclient
from konfusio.cli import parse_args
from konfusio.crawler import crawl
from konfusio.detector import detect_ecosystem
from konfusio.fetcher import fetch
from konfusio.parsers.js_parser import parse_js
from konfusio.registry_router import check_registry
from konfusio.risk import is_potential_confusion
from konfusio.output import print_results, export_json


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


def analyze_js(url, verbose=False):
    findings = []
    log(verbose, f"analyzing js {url}")
    content = fetch(url)
    if not content:
        return findings
    for pkg in parse_js(content):
        if is_potential_confusion(pkg, check_registry(pkg, "npm"), "npm", url):
            findings.append({"target": url, "package": pkg, "ecosystem": "npm", "source_file": url})
    return findings


def run_js_mode(urls, threads, verbose):
    findings = []
    urls = list(dict.fromkeys(urls))
    log(verbose, f"js mode, {len(urls)} files, {threads} threads")
    with ThreadPoolExecutor(max_workers=threads) as pool:
        futures = [pool.submit(analyze_js, u, verbose) for u in urls]
        for future in tqdm(as_completed(futures), total=len(futures), desc="Analyzing JS files"):
            findings.extend(future.result())
    return findings


def analyze_target(target, verbose):
    findings = []
    log(verbose, f"crawling {target}")
    files = crawl(target)
    log(verbose, f"{len(files)} candidate files at {target}")
    for file_url in tqdm(files, desc=f"Analyzing files ({urlparse(target).netloc})", leave=False):
        content = fetch(file_url)
        if not content:
            continue
        ecosystem, parser = detect_ecosystem(file_url, content)
        if not ecosystem:
            continue
        packages = parser(content)
        log(verbose, f"{len(packages)} packages in {file_url}")
        for pkg in packages:
            if is_potential_confusion(pkg, check_registry(pkg, ecosystem), ecosystem, file_url):
                findings.append({"target": target, "package": pkg, "ecosystem": ecosystem, "source_file": file_url})
    return findings


def dedupe(findings):
    seen, unique = set(), []
    for f in findings:
        key = (f["ecosystem"], f["package"], f["source_file"])
        if key not in seen:
            seen.add(key)
            unique.append(f)
    return unique


def main():
    args = parse_args()
    banner()
    httpclient.configure(timeout=args.timeout, proxy=args.proxy, insecure=args.insecure)

    targets = [args.url] if args.url else load_list(args.list)
    findings = []

    try:
        if args.js_mode:
            findings = run_js_mode(targets, args.threads, args.verbose)
        else:
            for target in tqdm(targets, desc="Scanning targets"):
                findings.extend(analyze_target(target, args.verbose))
    except KeyboardInterrupt:
        print("\n[!] interrupted", file=sys.stderr)

    findings = dedupe(findings)
    print_results(findings)
    if args.json:
        export_json(findings, args.json)


if __name__ == "__main__":
    main()
