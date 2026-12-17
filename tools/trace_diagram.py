"""Render the README stack diagram from the traced factorial executable."""
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parents[1]
TRACE = re.compile(r"(call|returned) factorial\s+base=(\d+) top=(\d+) bottom=(\d+)\s+\[(.*)\]")


def frames(log):
    calls = []
    rows = []
    for line in log.splitlines():
        match = TRACE.fullmatch(line)
        if not match:
            continue
        action, base, top, bottom, values = match.groups()
        cells = [int(x) for x in values.split(", ")]
        assert len(cells) == int(top)
        if action == "call":
            calls.append((int(base), int(bottom), cells))
        else:
            start, address, before = calls.pop()
            assert int(bottom) == address + 2
            assert cells[:-1] == before[:start]
            rows.append((before, cells[-1]))
    assert not calls and len(rows) == 5
    return list(reversed(rows))


def diagram(rows):
    parts = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="842" height="316" viewBox="0 0 842 316">',
        '<title>Five nested calls to factorial and their return values</title>',
        '<desc>Each blue pair is a saved argument and its copy for a pending multiply. '
        'The green cell holds the active argument. Return values grow from 1 to 120.</desc>',
        '<style>text{font:600 16px monospace;text-anchor:middle;fill:#214268}'
        '.label{font:600 15px sans-serif;fill:#72859c;text-anchor:start}'
        '.green{fill:#09604f}.arrow{fill:#72859c}</style>',
        '<text class="label" x="10" y="23">Call ↓</text>',
        '<text class="label" x="177" y="23">Value stack at entry</text>',
        '<text class="label" x="727" y="23">Return ↑</text>',
    ]

    def cell(x, y, width, value, active=False):
        color, ink = ("#c2efdf", "green") if active else ("#dfebfc", "blue")
        parts.append(f'<rect x="{x}" y="{y}" width="{width}" height="36" rx="6" fill="{color}"/>')
        parts.append(f'<text class="{ink}" x="{x + width // 2}" y="{y + 24}">{value}</text>')

    for i, (values, result) in enumerate(rows):
        y = 40 + i * 46
        cell(10, y, 143, f"factorial({values[-1]})")
        for slot, value in enumerate(values):
            cell(177 + 52 * slot, y, 46, value, slot == len(values) - 1)
        parts.append(f'<path d="M{177 + 52 * len(values) + 3} {y + 18} H705" '
                     'stroke="#8298ad" stroke-dasharray="3 5"/>')
        cell(727, y, 98, result, True)
    parts.extend([
        '<rect x="10" y="287" width="14" height="14" rx="3" fill="#dfebfc"/>',
        '<text class="label" x="33" y="300">Saved values</text>',
        '<rect x="177" y="287" width="14" height="14" rx="3" fill="#c2efdf"/>',
        '<text class="label" x="200" y="300">Current argument or result</text>',
        '</svg>',
    ])
    return "\n".join(parts) + "\n"


if __name__ == "__main__":
    run = subprocess.run([ROOT / "build" / "factorial.exe"], capture_output=True,
                         check=True, text=True, timeout=5)
    if not run.stderr:
        raise SystemExit("Run python demo.py --trace first.")
    (ROOT / "docs" / "factorial.svg").write_bytes(diagram(frames(run.stderr)).encode())
