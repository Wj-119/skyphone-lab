"""Reconstruct the chosen Lab source in a clean, detached upstream checkout."""
import argparse
from pathlib import Path
import subprocess

BASE = "6470130451b2d5246e930a66ccf7bd1a53e8a254"
STEPS = [
    ("proxy", "01-proxy.patch", "20a40902539743da976875c66cc2a8ae35e43319"),
    ("110", "02-lab110.patch", "e311d37e399f2121fe0a125135f01f229d46794c"),
    ("111", "03-shortcuts111.patch", "df48a6836e0aaa200fb9daa13c89671d38fc4276"),
]
# 118 descends from the manual baseline and omits the Shortcuts experiment.
TARGETS = {step[0]: STEPS[:i+1] for i, step in enumerate(STEPS)}
TARGETS["118"] = TARGETS["110"] + [
    ("118", "04-lab118-from-110.patch", "3d38030ca12c51fd9e2e91be883c998b3b72de3c"),
]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("checkout", type=Path)
    parser.add_argument("target", choices=list(TARGETS))
    args = parser.parse_args()
    checkout = args.checkout.resolve(strict=True)
    patches = Path(__file__).resolve().parent / "patches"

    def git(*cmd):
        return subprocess.check_output(
            ["git", "-c", "core.autocrlf=false", *cmd], cwd=checkout, text=True
        ).strip()

    if git("rev-parse", "--show-prefix") or git("rev-parse", "HEAD") != BASE:
        parser.error("Run against the root of a new checkout at " + BASE)
    if git("rev-parse", "--abbrev-ref", "HEAD") != "HEAD" or git("status", "--porcelain"):
        parser.error("Use a clean, detached checkout. Existing changes will be left alone.")

    for name, patch, expected in TARGETS[args.target]:
        path = str(patches / patch)
        git("apply", "--check", "--index", "--whitespace=error", path)
        git("apply", "--index", "--whitespace=error", path)
        actual = git("write-tree")
        if actual != expected:
            raise SystemExit(f"Unexpected source tree after {patch}: {actual}. Stop here.")
        print(f"Verified {name}  {actual}")
    git("diff", "--cached", "--check", BASE)
    print("Source changes staged for review. No build or signing was started.")


if __name__ == "__main__":
    main()
