# From parse-tree callbacks to stack frames

[README](../README.md) · [Original listener](../src/ExprListener.py) · [Executable emitter](../src/stackc.py) · [Tests](../tests/test_compiler.py)

## Project history

The public history reconstructs selected work from **January 28 to July 2, 2024**. Two snapshots use original Git dates. The others use file modification timestamps from the checkout or archive. The import commits have new IDs. There was no continuous development log for the intervening months.

| Date | What survives |
| --- | --- |
| January 28, 2024 | [MyLanguage grammar](../history/MyLanguage.g4) and the pinned ANTLR runtime from the first Git revision |
| January 30 | An earlier `Expr.g4` from the working directory |
| January 31 | The local Git revision containing the listener and driver, then a later ZIP with revised grammar, function-call handling and input |
| July 2 | The saved listener with its debug print disabled and a [new function-call input](../src/input.txt) |
| December 2026 | Reproducible parser generation, an executable integer backend, a replacement symbol table and runtime, tests, examples and diagrams |

The January grammar evolved from the earlier operator rules to the current [30 parser rules](../grammar/Expr.g4). The public edition omits course handouts, external exercises, the old C template and an earlier symbol-table implementation whose provenance was unclear.

To inspect the original output after running `python demo.py`, run the archived driver from its source directory.

```sh
cd src
python main.py
```

It emits the original C-like fragments for `input.txt`. Look for `goto f` and `label_0`. Return to the repository root for the other commands. The archived driver uses the regenerated parser and replacement symbol-table interface. Its printed fragments are historical output, not the input to GCC.

## 1. Parsing and precedence

The [grammar](../grammar/Expr.g4) separates disjunction, conjunction, equality, ordering, addition, multiplication, unary operations and primary expressions. Each level chooses which subexpressions bind more tightly. Left recursion in the additive rule makes subtraction left-associative.

Take `20 - 3 * 4 - 2`. A flat left-to-right evaluation would give 66. Subtracting the last two terms as a group would give 10. The correct result is 6.

```mermaid
flowchart TD
    A["−"] --> B["−"]
    A --> C["2"]
    B --> D["20"]
    B --> E["×"]
    E --> F["3"]
    E --> G["4"]
    classDef op fill:#e1f4ef,stroke:#258475,color:#104b40
    class A,B,E op
```

This is a simplified operator tree. Run `python src/stackc.py examples/precedence.expr --tree` for ANTLR's full parse tree, including the intervening grammar rules.

The grammar also splits statements into matched and unmatched conditionals. For `if (a) if (b) return 4; else return 7;`, the `else` belongs to the inner `if`. The test case sets `a = 1` and `b = 0` and checks for 7.

## 2. Turning child code into one value

ANTLR generates the lexer, parser and listener interface. The original [expression callbacks](../src/ExprListener.py#L263-L394) attach code to the parse contexts. When a parent exits, its child contexts have already been visited. The prototype combined the generated fragments directly. The runnable backend makes the contract explicit.

**Each expression must leave exactly one value on the stack.** For a binary expression, emit the left child, emit the right child and replace the pair with one result. Preserve operand order even for subtraction and division.

| Event | Live values, lowest address first |
| --- | --- |
| Push 20, 3 and 4 | `[20, 3, 4]` |
| Multiply | `[20, 12]` |
| Subtract | `[8]` |
| Push 2 | `[8, 2]` |
| Subtract | `[6]` |

The actual first subtraction in `build/precedence.c` is two instructions.

```c
m[top-2].i = checked((long long)m[top-2].i - m[top-1].i);
--top;
```

Logical AND and OR need a different rule. The emitter branches around the right operand when the left value already determines the result. For example, `0 && 1 / 0` returns 0 without evaluating the division. The two paths leave the same number of live cells.

## 3. Why calls need two stacks

The [runtime](../src/runtime.c) splits a shared 4,096-cell array between values growing upward and saved call information growing downward.

| Register | Meaning |
| --- | --- |
| `base` | First argument or local slot of the current function |
| `top` | Next free value slot |
| `bottom` | Lowest occupied control slot, initially 4,096 |

The compiler collects function names and arities before walking their bodies. This supports forward calls and lets it reject incorrect argument counts. A call evaluates its arguments left to right, saves a continuation label and the caller's base, then jumps to a function label in the generated C `main`.

Here is the recursive call site from `build/factorial.c`, with tracing omitted.

```c
reserve(2);
m[--bottom].l = &&label_2;
m[--bottom].i = base;
base = top - 1;
goto fn_factorial;
label_2: ;
m[top-2].i = checked((long long)m[top-2].i * m[top-1].i);
--top;
```

The `&&label_2` expression takes the address of a label, a GNU C extension. Recursive invocations can use the same return label because each call saves a different frame base. Returning writes one result into the callee's first slot, drops its remaining locals and temporaries, restores the caller's base and jumps to the saved location.

```c
m[base].i = m[top-1].i;
top = base + 1;
base = m[bottom++].i;
goto *m[bottom++].l;
```

A shortened trace shows what survives as the function unwinds.

```text
call factorial     base=0 top=1 bottom=4092  [5]
call factorial     base=2 top=3 bottom=4090  [5, 5, 4]
...
returned factorial base=0 top=3 bottom=4092  [5, 5, 24]
returned factorial base=0 top=1 bottom=4094  [120]
returned main      base=0 top=1 bottom=4096  [120]
```

The first `5` is the parameter, the second is a pending operand and `24` is the result of the nested call. Two values collapse to `120` before the function returns. The test checks that all five calls return and the control stack reaches its initial boundary.

## 4. Lexical scope and runtime storage

The [symbol table](../src/symbol_table.py) retains a tree of lexical scopes for visualization. A function starts with slot zero. Every initialized variable gets a frame-relative slot. Entering a block saves the next free slot number. Leaving restores it and removes the block's values from the live stack.

Name lookup walks from the innermost scope toward its parents. The initializer is processed before binding the new name, so `int x = x + 1;` inside a block can read its enclosing `x`. An assignment can update an outer binding. The same spelling declared twice in one scope is an error.

The [scope graph](scopes.svg) describes compile-time bindings. A recursive function has one lexical definition but many runtime frames. To regenerate both diagrams, run the following from the repository root. Graphviz is only needed for the final command.

```sh
python demo.py --trace
python tools/trace_diagram.py
dot -Tsvg build/scopes.dot -o docs/scopes.svg
```

## Boundaries

- Each program needs an integer `main` with zero parameters. Functions accept and return integers. Each declaration must initialize one variable. Use braces for declarations inside conditionals.
- The grammar includes loop and floating-point syntax that the emitter rejects. The archived `goto_expression` and `struct_expression` rules are unreachable from the program entry rule. The historical string rule is absent from the active grammar.
- The test target uses 32-bit signed integers. Arithmetic widens to `long long` before checking the result. Division truncates toward zero. Runtime checks report overflow, division by zero, exhausted stack space and execution reaching the end of a function without a return.
- Source lines and columns in diagnostics are one-based. The first lexer, parser or semantic error stops compilation. There is no full data-flow analysis or optimizer.
- The generated executable runs native code. Run examples you trust. The compiler provides no sandbox or execution-time limits for arbitrary inputs.

## Rebuilding the parser safely

Run `python tools/generate.py` after a grammar change. It verifies the ANTLR JAR, generates into a temporary directory, then copies only `ExprLexer.py` and `ExprParser.py` into `src/`. Listener generation stays enabled so the parser calls the listener hooks. The freshly generated listener skeleton is discarded, preserving the handwritten [ExprListener.py](../src/ExprListener.py). CI checks this file for changes after generation.
