import json

from colorama import Fore, init

init(autoreset=True)


def print_results(findings):
    if not findings:
        print("\nNo Dependency Confusion risks detected.\n")
        return
    print(f"\n\U0001f525 Potential Dependency Confusion Findings ({len(findings)}):\n")
    for f in findings:
        print(Fore.RED + "--------------------------------")
        print(Fore.MAGENTA + f"Target     : {f['target']}")
        print(Fore.YELLOW + f"Package    : {f['package']}")
        print(Fore.CYAN + f"Ecosystem  : {f['ecosystem']}")
        print(Fore.GREEN + f"Source file: {f['source_file']}")
    print(Fore.RED + "--------------------------------")


def export_json(findings, path):
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(findings, fh, indent=4, ensure_ascii=False)
