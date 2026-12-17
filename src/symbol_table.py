"""Lexical lookup for the runnable edition. Addresses are frame-relative."""
from dataclasses import dataclass, field
import json


@dataclass
class Scope:
    label: str
    parent: int | None
    symbols: dict = field(default_factory=dict)


class SymbolTable:
    def __init__(self, root):
        self.scopes = [Scope(root, None)]
        self.current = 0

    def add_scope(self, name):
        self.scopes.append(Scope(name, self.current))
        self.current = len(self.scopes) - 1

    def climb(self):
        parent = self.scopes[self.current].parent
        if parent is None:
            raise ValueError("Cannot leave root scope")
        self.current = parent

    def add(self, name, value):
        bindings = self.scopes[self.current].symbols
        if name in bindings:
            raise ValueError(f"duplicate declaration of '{name}'")
        bindings[name] = value

    def get(self, name):
        index = self.current
        while index is not None:
            scope = self.scopes[index]
            if name in scope.symbols:
                return scope.symbols[name]
            index = scope.parent
        raise ValueError(f"undeclared name '{name}'")

    def dot(self):
        lines = [
            'digraph scopes {',
            'graph [bgcolor="transparent", rankdir=LR, nodesep=0.35, ranksep=0.55, pad=0.15];',
            'node [shape=box, style="rounded,filled", fontname="Helvetica", fontsize=13,'
            ' fontcolor="#153b53", color="#6e9eb9", margin="0.22,0.14"];',
            'edge [color="#698ba3", arrowsize=0.65];',
        ]
        for index, scope in enumerate(self.scopes):
            fields = [scope.label]
            for name, value in scope.symbols.items():
                fields.append(f"{name}   /   slot {value}" if index else f"{name}   /   {value}")
            label = json.dumps("\n".join(fields))
            fill = "#e0f6ed" if scope.parent not in (0, None) else "#edf4fc"
            lines.append(f's{index} [label={label}, fillcolor="{fill}"];')
            if index:
                lines.append(f's{scope.parent} -> s{index};')
        return "\n".join(lines + ["}"]) + "\n"
