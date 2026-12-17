"""Regenerate the parser without ever generating over ExprListener.py."""
import hashlib
from pathlib import Path
import shutil
import subprocess
import tempfile
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parents[1]
VERSION = "4.13.0"
DIGEST = "bc6f4abc0d225a27570126c51402569f000a8deda3487b70e7642840e570e4a6"
NAME = f"antlr-{VERSION}-complete.jar"


def generate():
    build = ROOT / "build"
    build.mkdir(exist_ok=True)
    jar = build / NAME
    if jar.exists():
        data = jar.read_bytes()
    else:
        with urlopen(f"https://www.antlr.org/download/{NAME}", timeout=60) as response:
            data = response.read()
    if hashlib.sha256(data).hexdigest() != DIGEST:
        raise SystemExit(f"ANTLR checksum mismatch in {jar}")
    if not jar.exists():
        jar.write_bytes(data)

    with tempfile.TemporaryDirectory(dir=build) as temp:
        subprocess.run(["java", "-jar", str(jar), "-Dlanguage=Python3",
                        "-listener", "-no-visitor", "-o", temp, "Expr.g4"],
                       cwd=ROOT / "grammar", check=True)
        for file in ("ExprLexer.py", "ExprParser.py"):
            shutil.copyfile(Path(temp) / file, ROOT / "src" / file)
    print(f"Generated lexer and parser with ANTLR {VERSION}")


if __name__ == "__main__":
    generate()
