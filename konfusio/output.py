import json
import sys
import threading

from colorama import Fore, Style, init
from tqdm import tqdm

init(autoreset=True)


class Sink:
    def __init__(self, output_path=None):
        self.lock = threading.Lock()
        self.seen = set()
        self.findings = []
        self.fh = open(output_path, "w", encoding="utf-8") if output_path else None

    def add(self, finding):
        key = (finding["ecosystem"], finding["package"], finding["source_file"])
        with self.lock:
            if key in self.seen:
                return
            self.seen.add(key)
            self.findings.append(finding)
            colored = (
                Fore.RED + "[+] " + Style.RESET_ALL
                + Fore.YELLOW + finding["package"] + Style.RESET_ALL
                + Fore.CYAN + f" [{finding['ecosystem']}] " + Style.RESET_ALL
                + finding["source_file"]
            )
            tqdm.write(colored, file=sys.stdout)
            if self.fh:
                self.fh.write(f"{finding['package']} [{finding['ecosystem']}] {finding['source_file']}\n")
                self.fh.flush()

    def close(self):
        if self.fh:
            self.fh.close()


def print_summary(findings):
    if findings:
        print(Fore.RED + f"\n\U0001f525 {len(findings)} potential dependency confusion finding(s)", file=sys.stderr)
    else:
        print("\nNo Dependency Confusion risks detected.", file=sys.stderr)


def export_json(findings, path):
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(findings, fh, indent=4, ensure_ascii=False)
