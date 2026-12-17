from pathlib import Path
import subprocess
import sys

import pytest

from stackc import CompileError, compile_tree, parse

ROOT = Path(__file__).resolve().parents[1]


def emit(source):
    return compile_tree(parse(source)[1])


def execute(source, folder, trace=False):
    executable = folder / "program.exe"
    code = emit(source).code
    flags = ["-DTRACE"] if trace else []
    subprocess.run(["gcc", "-std=gnu11", "-O2", *flags, "-x", "c", "-", "-o", executable],
                   input=code, text=True, check=True, timeout=30)
    return subprocess.run([executable], capture_output=True, text=True, timeout=5)


@pytest.mark.parametrize("expr,expected", [
    ("20 - 3 * 4 - 2", 6), ("(20 - 3) * 4", 68), ("18 / 3 / 2", 3),
    ("-7 / 2", -3), ("!false && true", 1), ("1 || 1 / 0", 1),
    ("0 && 1 / 0", 0), ("2 xor 1", 0), ("4 > 3 && 2 != 1", 1), ("0008", 8),
])
def test_expression(expr, expected, tmp_path):
    result = execute(f"int main() {{ return {expr}; }}", tmp_path)
    assert result.returncode == 0
    assert int(result.stdout) == expected


def test_nested_calls_and_forward_reference(tmp_path):
    program = """int main() { return sub(sub(12, 3), sub(8, 6)); }
                 int sub(int x, int y) { return x - y; }"""
    assert execute(program, tmp_path).stdout.strip() == "7"


def test_recursion(tmp_path):
    program = (ROOT / "examples/factorial.expr").read_text()
    result = execute(program, tmp_path, trace=True)
    assert result.stdout.strip() == "120"
    assert result.stderr.count("call factorial") == 5
    assert result.stderr.count("returned factorial") == 5
    assert "base=0 top=1 bottom=4096  [120]" in result.stderr


def test_shadowing_and_assignment(tmp_path):
    program = (ROOT / "examples/scopes.expr").read_text()
    result = execute(program, tmp_path, trace=True)
    assert result.stdout.strip() == "13"
    assert "base=3 top=4 bottom=4092  [7, 0, 3, 3]" in result.stderr
    scopes = emit(program).symbol_table.scopes
    assert scopes[2].symbols == {"x": 0, "total": 1}
    assert scopes[3].symbols == {"x": 2}


def test_dangling_else(tmp_path):
    src = "int main() { if (1) if (0) return 4; else return 7; return 2; }"
    assert execute(src, tmp_path).stdout.strip() == "7"


def test_reuse_slot_after_block(tmp_path):
    src = "int main() { int x = 1; { int x = x + 1; } int y = 3; return x + y; }"
    assert execute(src, tmp_path).stdout.strip() == "4"


@pytest.mark.parametrize("source,issue", [
    ("int main(){ return z; }", "undeclared name"),
    ("int main(){ int a=1; int a=2; return a; }", "duplicate declaration"),
    ("int main(){ return main(1); }", "expects 0 arguments"),
    ("int main(){ return foo(); }", "unknown function"),
    ("int main(){ return 1.5; }", "floating point"),
    ("int main(){ loop 1 ; return 1; }", "loops are parse-only"),
    ("int main(){ return 2147483648; }", "out of range"),
    ("int main(){ int a; return 0; }", "initialize"),
    ("int main(){ return 1 }", "1:"),
    ("int main(){ return @1; }", "token recognition"),
    ("int a(){return 2;}", "expected int main"),
])
def test_diagnostics(source, issue):
    with pytest.raises(CompileError, match=issue):
        emit(source)


@pytest.mark.parametrize("source,issue", [
    ("int main(){return 1 / 0;}", "division by zero"),
    ("int main(){return main();}", "stack capacity exceeded"),
    ("int main(){return 2147483647 + 1;}", "integer overflow"),
    ("int main(){}", "missing return"),
])
def test_runtime_checks(source, issue, tmp_path):
    result = execute(source, tmp_path)
    assert result.returncode == 2
    assert issue in result.stderr


def test_original_listener_and_input(tmp_path):
    src = ROOT / "src"
    output = subprocess.run([sys.executable, "main.py"], cwd=src, text=True,
                            check=True, capture_output=True).stdout
    assert "goto f" in output and "label_0:" in output
    assert execute((src / "input.txt").read_text(), tmp_path).stdout.strip() == "0"


def test_position_of_scope_error():
    with pytest.raises(CompileError, match="5:12: undeclared name 'x'"):
        emit((ROOT / "examples/invalid.expr").read_text())
