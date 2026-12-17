# ANTLR Stack Compiler

A compiler for a small C-like language. ANTLR builds the parse tree, a Python listener emits GNU C, and GCC builds a program whose stack you can inspect as it runs.

<p>
  <img src="docs/icons/python.svg" width="19" height="19" alt=""> Python &nbsp;&nbsp;
  <img src="docs/icons/c.svg" width="19" height="19" alt=""> C &nbsp;&nbsp;
  <img src="docs/icons/gnu.svg" width="19" height="19" alt=""> GCC &nbsp;&nbsp;
  <img src="docs/icons/pytest.svg" width="19" height="19" alt=""> pytest &nbsp;&nbsp;
  <img src="docs/icons/githubactions.svg" width="19" height="19" alt=""> GitHub Actions
</p>

[Original 2024 listener](src/ExprListener.py) · [Grammar](grammar/Expr.g4) · [Stack design](docs/design.md) · [CI results](https://github.com/alirezaprf/antlr-stack-compiler/actions/workflows/checks.yml)

## Where does the 5 go while factorial computes the 4?

```c
int factorial(int n) {
    if (n <= 1) return 1;
    return n * factorial(n - 1);
}

int main() {
    return factorial(5);
}
```

The answer is in the first two cells of the second row. One `5` is the caller's parameter. The other is the left operand waiting for `factorial(4)` to return. The new call receives `4` in its own frame.

![Five calls to factorial with the saved operands, active argument and return value for each call](docs/factorial.svg)

Read the calls **down** and the results **up**. The [diagram generator](tools/trace_diagram.py) reads actual events from the compiled [factorial program](examples/factorial.expr). The returned `24` replaces the argument `4`. The suspended multiplication can now compute `5 × 24`.

## Why this was difficult

This was one of my hardest university projects. Once the parser recognized a function call, I still had to work out **what must survive the jump**. The caller needs its local variables, any partially evaluated expression and a place to resume. A single misplaced stack update can produce the right result for one call and the wrong result for two.

In 2024 I worked through the grammar, operator precedence, the dangling-`else` problem, and code generation in an ANTLR listener. The [original call handler](src/ExprListener.py#L404-L449) shows the design taking shape. It allocates a fresh label, saves a return location and jumps to the function. The [original listener](src/ExprListener.py) contains logic in 21 of its 28 exit callbacks. ANTLR supplied the callback structure. The work was deciding what code each child should leave for its parent.

The original prototype emitted C fragments. The **2026 runnable edition** keeps that listener intact and extends it with a [separate emitter](src/stackc.py), a small [runtime](src/runtime.c) and executable tests for the integer subset. [See which parts came from each version](docs/design.md#project-history).

## Run it

Use Python 3.11 in a virtual environment, a Java runtime and GCC on your path. CI uses Java 17. The first run downloads ANTLR 4.13.0 from antlr.org and verifies its SHA-256 digest.

```sh
python -m pip install -r requirements-dev.txt
python demo.py
```

```text
Generated lexer and parser with ANTLR 4.13.0
precedence -> 6
scopes -> 13
factorial -> 120
```

Run `python demo.py --trace` to see every call and return. The driver leaves the generated C, executable and scope graph for each example in `build/`. The executable suffix is `.exe` on all platforms.

## From grammar to executable

```mermaid
flowchart LR
    A["Expr.g4"] -->|ANTLR| B["Lexer + parser"]
    S["Source"] --> B
    B -->|Parse tree| C["Python listener"]
    C -->|Code| D["GNU C"]
    C -->|Bindings| E["Scope graph"]
    D -->|GCC| F["Executable"]
    classDef output fill:#e0f6ed,stroke:#278579,color:#11473e
    class E,F output
```

After the first demo run, inspect each stage separately.

```sh
python src/stackc.py examples/precedence.expr --tree
python src/stackc.py examples/scopes.expr -o build/scopes.c --scopes build/scopes.dot
gcc -std=gnu11 -O2 build/scopes.c -o build/scopes.exe
./build/scopes.exe
python -m pytest -q
```

## Two variables called x

The [scope example](examples/scopes.expr) declares `x = 7` in `main`, then shadows it with `x = 3` inside a block. The inner call to `twice(x)` stores `6` in the outer `total`. After the block ends, `total + x` is **13**.

![Scope tree showing the parameter of twice, the locals of main and an inner x with its own slot](docs/scopes.svg)

Slot numbers are relative to the function's frame. Both `twice` and `main` can have a slot zero. The inner block uses slot two because it shares the frame of `main`.

Try `python src/stackc.py examples/invalid.expr` to see a name used after its scope ends.

```text
examples/invalid.expr:5:12: undeclared name 'x'
```

## Language coverage

| Stage | Supported |
| --- | --- |
| Executable | Integer functions, parameters, forward calls, recursion, initialized locals, assignment, nested blocks, `if`/`else` and returns |
| Expressions | Arithmetic, comparisons, unary minus, `!`, short-circuit `&&` and `\|\|`, logical `xor` and Boolean literals as integers |
| Parse only | Loop forms, floating point, non-integer type declarations, increment and decrement |
| Outside the current language | Arrays, strings, user-defined structures and source-level jumps |

The compiler targets GNU C with computed jumps. The language is a coursework subset with its own grammar and calling convention. See [limitations and diagnostics](docs/design.md#boundaries) before extending it.

[MIT license](LICENSE) · [Icon credits](docs/icons/README.md)
