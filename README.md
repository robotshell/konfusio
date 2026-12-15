<h1 align="center">
  <br>
  <a href="https://github.com/robotshell/konfusio"><img src="konfusio.png" alt="konfusio" style="width:100%"></a>
</h1>

# Konfusio

**Konfusio** is a multi-ecosystem Dependency Confusion detection tool designed for serious Bug Bounty hunters and security researchers.

It crawls targets, discovers dependency manifests automatically, extracts real package names, checks the correct public registry for each ecosystem, and highlights **realistic Dependency Confusion risks**.

Konfusio focuses on **exploitable** scenarios, not noisy multi-registry guessing

---

## 🚀 Features

- Multi-registry support:
  - **npm** → JavaScript (.js, package.json, package-lock.json)
  - **PyPI** → Python (requirements.txt)
  - **Maven Central** → Java (pom.xml)
  - **RubyGems** → Ruby (Gemfile)
  - **Packagist** → PHP (composer.json)
  - **Go Modules** → Go (go.mod)
  - **NuGet** → .NET (.csproj, packages.config)
- Single target or multiple targets from file
- Automatic crawling and manifest discovery
- Intelligent corporate-name heuristics
- Real Dependency Confusion detection (not artificial scoring)
- Treats registry errors as unknown, so a timeout never becomes a false positive
- Shows exact vulnerable file
- JSON export support
- Registry caching to reduce duplicate queries
- Modular registry architecture
- Multi-threaded HTTP requests (--threads)
- Proxy support for routing through Burp (--proxy)

---

## 🧠 What is Dependency Confusion?

Dependency Confusion occurs when a private or internal package name is unintentionally exposed and does not exist in the corresponding public registry.

If an attacker registers that package name publicly, build systems may download the malicious version instead of the internal one.

Konfusio detects:

- Internal-looking package names

- Missing packages in public registries

- Exact source file where the dependency was found

- Ecosystem-specific exposure
---

## 📦 Installation

```bash
git clone https://github.com/robotshell/konfusio.git
cd konfusio
pip install -r requirements.txt
```

Python 3.9 or newer is required.

## ⚙️ Usage
Scan a single target
```bash
python3 main.py -u https://target.com
```

Scan multiple targets
```bash
python3 main.py -l targets.txt
```

Analyze a direct JS file list
```bash
python3 main.py -l targets_js.txt --js-mode
```
- --js-mode → Forces Konfusio to treat input as direct JS URLs

- No crawling, no manifest discovery, only the JS parser

- Only checks the npm registry

- Works well for thousands of JS files

Route through a proxy and raise concurrency
```bash
python3 main.py -l targets.txt --proxy http://127.0.0.1:8080 -k --threads 20
```

JSON output
```bash
python3 main.py -u https://target.com --json report.json
```

## 🛠️ Options
```
-u, --url URL        single target url
-l, --list FILE      file with one url per line
--js-mode            treat input as direct js urls, npm only
--threads N          concurrent workers (default 5)
--timeout SECONDS    request timeout (default 10)
-p, --proxy PROXY    http or socks5 proxy
-k, --insecure       skip tls verification
--json FILE          export findings to a json file
-v, --verbose        verbose output
--version            show version
```

## 🔍 Example Output
```bash
Scanning targets: 100%|████████████████|
Analyzing files (corp.com): 100%|████████████|

🔥 Potential Dependency Confusion Findings (1):

--------------------------------
Target     : https://corp.com
Package    : @corp/internal-auth
Ecosystem  : npm
Source file: https://corp.com/static/app.js
--------------------------------
```

If no risks are found:

```
No Dependency Confusion risks detected.
```

## 📐 Risk Logic
A package is flagged when:

- It looks internal or corporate (scoped npm packages, or names with keywords like internal, corp, private, secret, shared)

- The public registry answers with a definite 404, so the package really is absent

- It was found in a real dependency context (manifest or JS import)

Konfusio does NOT:

- Inflate scores artificially

- Flag public packages like jquery

- Flag a package when the registry errors out or times out (treated as unknown)

- Check unrelated registries

- Generate noisy false positives

## 📜 License
MIT License

## 🛡️ Responsible Usage

This tool is intended for:
- Authorized security testing.
- Bug bounty programs within scope.
- Research environments.

Important: Do not publish or register potentially private packages without authorization. Always follow responsible disclosure policies.
