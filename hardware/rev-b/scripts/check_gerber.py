"""Controlla il contorno e le forature esportate in rev-b/fab/gerber.

Legge Edge_Cuts (coordinate X/Y, archi G02/G03) e i file Excellon, e stampa dimensioni del
contorno, numero di tratti e di archi, e i fori per diametro. Python di sistema, nessuna dipendenza.

    python hardware/rev-b/scripts/check_gerber.py
"""

from __future__ import annotations

import re
import sys
from collections import Counter
from pathlib import Path

GERBER = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent / "fab" / "gerber"


def edge() -> None:
    path = next(GERBER.glob("*Edge_Cuts.gm1"))
    text = path.read_text()
    fmt = re.search(r"%FSLAX(\d)(\d)Y\d\d\*%", text)
    decimals = int(fmt.group(2))
    xs, ys = [], []
    lines = arcs = 0
    mode = "G01"
    for m in re.finditer(r"(G0[123])?X(-?\d+)Y(-?\d+)(I-?\d+J-?\d+)?D0([123])\*", text):
        if m.group(1):
            mode = m.group(1)
        x, y = int(m.group(2)) / 10**decimals, int(m.group(3)) / 10**decimals
        xs.append(x)
        ys.append(y)
        if m.group(5) == "1":
            # un tratto con I/J e' un arco anche se il G02/G03 sta su una riga precedente
            if mode == "G01" and not m.group(4):
                lines += 1
            else:
                arcs += 1
    width = max(xs) - min(xs)
    height = max(ys) - min(ys)
    print(f"contorno: {width:.3f} x {height:.3f} mm, {lines} tratti dritti, {arcs} archi")


def drills() -> None:
    for path in sorted(GERBER.glob("*.drl")):
        text = path.read_text()
        tools = {t: float(d) for t, d in re.findall(r"^(T\d+)C([\d.]+)", text, re.M)}
        count = Counter()
        current = None
        for line in text.splitlines():
            if re.fullmatch(r"T\d+", line):
                current = line
            elif line.startswith("X") and current:
                count[tools[current]] += 1
        print(f"{path.name}: " + ", ".join(f"{n} fori da {d} mm" for d, n in sorted(count.items())))


if __name__ == "__main__":
    edge()
    drills()
