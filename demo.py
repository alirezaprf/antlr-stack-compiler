"""Regenerate the parser and compile the bundled examples with GCC."""
import argparse
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent


def run(*cmd, **kwargs):
    return subprocess.run(cmd, check=True, cwd=ROOT, **kwargs)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--trace", action="store_true", help="print stack frames to stderr")
    args = parser.parse_args()
    run(sys.executable, "tools/generate.py")
    for example, expected in [("precedence", "6"), ("scopes", "13"), ("factorial", "120")]:
        out = ROOT / "build" / example
        run(sys.executable, "src/stackc.py", f"examples/{example}.expr",
            "-o", out.with_suffix(".c"), "--scopes", out.with_suffix(".dot"))
        flags = ["-DTRACE"] if args.trace else []
        run("gcc", "-std=gnu11", "-O2", *flags, out.with_suffix(".c"),
            "-o", out.with_suffix(".exe"))
        result = run(out.with_suffix(".exe"), text=True, stdout=subprocess.PIPE,
                     timeout=5).stdout.strip()
        if result != expected:
            raise SystemExit(f"{example} expected {expected}, got {result}")
        print(f"{example} -> {result}", flush=True)


if __name__ == "__main__":
    main()
