"""Executable integer subset built on the 2024 listener."""
import argparse
from pathlib import Path
import sys

from antlr4 import CommonTokenStream, InputStream, ParseTreeWalker
from antlr4.error.ErrorListener import ErrorListener
from ExprLexer import ExprLexer
from ExprParser import ExprParser
from ExprListener import ExprListener


class CompileError(ValueError):
    pass


class Diagnostics(ErrorListener):
    def syntaxError(self, recognizer, offendingSymbol, line, column, msg, e):
        raise CompileError(f"{line}:{column + 1}: {msg}")


def error(ctx, message):
    raise CompileError(f"{ctx.start.line}:{ctx.start.column + 1}: {message}")


def parse(text):
    lexer = ExprLexer(InputStream(text))
    parser = ExprParser(CommonTokenStream(lexer))
    for stage in (lexer, parser):
        stage.removeErrorListeners()
        stage.addErrorListener(Diagnostics())
    return parser, parser.program()


class StackEmitter(ExprListener):
    def enterProgram(self, ctx):
        self.arity = {}
        node = ctx.function_list()
        while node:
            fn = node.function_def()
            name = fn.IDENTIFIER().getText()
            if name in self.arity:
                error(fn, f"duplicate function '{name}'")
            count = len(fn.arguments().argument()) if fn.arguments() else 0
            self.arity[name] = count
            self.symbol_table.add(name, f"arity {count}")
            node = node.function_list()
        if self.arity.get("main") != 0:
            error(ctx, "expected int main()")

    def call(self, name):
        resume = self.labeler.new_label()
        return (f"reserve(2);\nm[--bottom].l = &&{resume};\n"
                f"m[--bottom].i = base;\nbase = top - {self.arity[name]};\n"
                f'trace("call {name}");\ngoto fn_{name};\n{resume}: ;\n'
                f'trace("returned {name}");\n')

    def exitProgram(self, ctx):
        body = self.call("main") + 'printf("%d\\n", m[0].i);\nreturn 0;\n'
        body += ctx.function_list().code
        runtime = Path(__file__).with_name("runtime.c").read_text(encoding="utf-8")
        lines = [line if line.startswith(("fn_", "label_")) else "    " + line
                 for line in body.splitlines() if line.strip()]
        self.code = runtime.replace("    /* GENERATED */", "\n".join(lines))

    def enterFunction_def(self, ctx):
        self.symbol_table.add_scope(ctx.IDENTIFIER().getText())
        self.slots = 0

    def exitFunction_def(self, ctx):
        name = ctx.IDENTIFIER().getText()
        ctx.code = f"fn_{name}: ;\n" + ctx.block().code + 'fail("missing return");\n'
        self.symbol_table.climb()

    def exitType(self, ctx):
        if ctx.getText() != "int":
            error(ctx, "only int is supported by the C emitter")

    def bind(self, ctx):
        try:
            self.symbol_table.add(ctx.IDENTIFIER().getText(), self.slots)
        except ValueError as exc:
            error(ctx, str(exc))
        self.slots += 1

    def lookup(self, ctx):
        try:
            return self.symbol_table.get(ctx.IDENTIFIER().getText())
        except ValueError as exc:
            error(ctx, str(exc))

    def exitArgument(self, ctx):
        self.bind(ctx)

    def exitArguments(self, ctx):
        ctx.code = ""  # Arguments already occupy their slots on entry.

    def enterBlock(self, ctx):
        ctx.start_slot = self.slots
        if isinstance(ctx.parentCtx, ExprParser.Function_defContext):
            return
        self.symbol_table.add_scope(f"block at line {ctx.start.line}")

    def exitBlock(self, ctx):
        super().exitBlock(ctx)
        if not isinstance(ctx.parentCtx, ExprParser.Function_defContext):
            self.symbol_table.climb()
            self.slots = ctx.start_slot
            ctx.code += f"top = base + {self.slots};\n"

    def exitVar(self, ctx):
        if not ctx.expression():
            error(ctx, "initialize each local variable")
        # Leave the initializer on the stack as the new local.
        self.bind(ctx)
        ctx.code = ctx.expression().code

    def exitVar_list(self, ctx):
        if ctx.var_list():
            error(ctx, "use one declaration per statement")
        super().exitVar_list(ctx)

    def enterLoop_stmt(self, ctx):
        error(ctx, "loops are parse-only")

    def exitConditionWithElse(self, ctx):
        head = ctx.start.text
        if head == "if":
            return self.branch(ctx)
        if head == "return":
            if not ctx.expression():
                error(ctx, "expected a return value")
            ctx.code = ctx.expression().code + (
                "m[base].i = m[top-1].i;\ntop = base + 1;\n"
                "base = m[bottom++].i;\ngoto *m[bottom++].l;\n")
        elif ctx.var_list():
            if not isinstance(ctx.parentCtx, ExprParser.StatementContext) or not isinstance(
                    ctx.parentCtx.parentCtx, ExprParser.Statement_listContext):
                error(ctx, "put conditional declarations in braces")
            super().exitConditionWithElse(ctx)
        elif ctx.IDENTIFIER():
            slot = self.lookup(ctx)
            if not ctx.expression():
                error(ctx, "use an explicit assignment")
            ctx.code = ctx.expression().code + f"m[base+{slot}].i = m[--top].i;\n"
        elif ctx.expression():
            ctx.code = ctx.expression().code + "--top;\n"
        else:
            super().exitConditionWithElse(ctx)

    def branch(self, ctx):
        other, end = self.labeler.new_label(), self.labeler.new_label()
        ctx.code = ctx.getChild(2).code + f"if (!m[--top].i) goto {other};\n"
        ctx.code += ctx.getChild(4).code + f"goto {end};\n{other}: ;\n"
        if ctx.getChildCount() == 7:
            ctx.code += ctx.getChild(6).code
        ctx.code += f"{end}: ;\n"

    exitConditionNoElse = branch

    def binary(self, ctx):
        ctx.code = ctx.getChild(0).code
        if ctx.getChildCount() == 1:
            return
        op = ctx.getChild(1).getText()
        rhs = ctx.getChild(2).code
        if op in ("&&", "||"):
            end = self.labeler.new_label()
            test = "!" if op == "&&" else ""
            ctx.code += f"if ({test}m[top-1].i) goto {end};\n--top;\n"
            ctx.code += rhs + f"{end}: m[top-1].i = !!m[top-1].i;\n"
            return
        ctx.code += rhs
        if op == "/":
            ctx.code += 'if (!m[top-1].i) fail("division by zero");\n'
        expr = f"(long long)m[top-2].i {op} m[top-1].i"
        if op == "xor":
            expr = "!!m[top-2].i != !!m[top-1].i"
        ctx.code += f"m[top-2].i = checked({expr});\n--top;\n"

    exitAddSubExp = exitMultiplicativeExp = exitEqualityExp = binary
    exitOrExp = exitAndExp = exitRelationalExp = binary

    def exitUnaryExp(self, ctx):
        if ctx.primaryExp():
            return super().exitUnaryExp(ctx)
        op = ctx.getChild(0).getText()
        ctx.code = ctx.unaryExp().code + f"m[top-1].i = checked({op}(long long)m[top-1].i);\n"

    def exitPrimaryExp(self, ctx):
        if ctx.number():
            ctx.code = ctx.number().code
        elif ctx.expression():
            ctx.code = ctx.expression().code
        elif not ctx.IDENTIFIER():
            ctx.code = "push(1);\n" if ctx.getText() == "true" else "push(0);\n"
        elif ctx.getChildCount() == 1:
            ctx.code = f"push(m[base+{self.lookup(ctx)}].i);\n"
        else:
            name = ctx.IDENTIFIER().getText()
            args = ctx.parameters()
            count = len(args.expression()) if args else 0
            if name not in self.arity:
                error(ctx, f"unknown function '{name}'")
            if count != self.arity[name]:
                error(ctx, f"'{name}' expects {self.arity[name]} arguments, got {count}")
            ctx.code = (args.code if args else "") + self.call(name)

    def exitNumber(self, ctx):
        if not ctx.INTEGER():
            error(ctx, "floating point is parse-only")
        value = ctx.getText().lstrip("0") or "0"
        if len(value) > 10 or int(value) > 2147483647:
            error(ctx, "integer literal out of range")
        ctx.code = f"push({value});\n"


def compile_tree(tree):
    emitter = StackEmitter()
    ParseTreeWalker().walk(emitter, tree)
    return emitter


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("source", type=Path)
    cli.add_argument("-o", type=Path, help="write generated C to this path")
    cli.add_argument("--tree", action="store_true", help="print the parse tree and stop")
    cli.add_argument("--scopes", type=Path, help="write Graphviz DOT")
    args = cli.parse_args()
    try:
        parser, tree = parse(args.source.read_text(encoding="utf-8"))
        if args.tree:
            print(tree.toStringTree(recog=parser))
            return
        emitter = compile_tree(tree)
        if args.scopes:
            args.scopes.write_text(emitter.symbol_table.dot(), encoding="utf-8")
        if args.o:
            args.o.write_text(emitter.code, encoding="utf-8")
        else:
            print(emitter.code, end="")
    except (CompileError, OSError) as exc:
        cli.exit(1, f"{args.source}:{exc}\n")


if __name__ == "__main__":
    main()
