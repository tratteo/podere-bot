"""Trasforma il netlist KiCad in una tabella markdown per la revisione.

Lo schema generato non e' pensato per essere letto a occhio: questa tabella dice, net per
net, quali piedini sono collegati fra loro ed e' il modo piu' veloce per controllare che il
progetto elettrico sia quello che si voleva.

Uso:
    python hardware/rev-d/scripts/netlist_table.py <netlist.net> <output.md>
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

NET_START = re.compile(r"^\s*\(net\s*$")
NET_NAME = re.compile(r'\(name "([^"]*)"\)')
REF = re.compile(r'\(ref "([^"]*)"\)')
PIN = re.compile(r'\(pin "([^"]*)"\)')

# ordine di lettura: prima l'alimentazione, poi i segnali, poi i contatti verso il campo
ORDER = [
    "+5V_PI",
    "+5V",
    "+3V3",
    "GND",
    "GPIO17",
    "GPIO22",
    "GPIO27",
    "GPIO18",
    "GPIO23",
    "GPIO24",
    "GPIO25",
    "GPIO12",
    "K1",
    "K2",
    "K3",
    "K4",
    "K5",
    "K6",
    "OC1",
    "OC2",
    "SIG",
    "OW_DATA",
    "OW_PROT",
]


def parse(path: Path) -> dict[str, list[str]]:
    nets: dict[str, list[str]] = {}
    name: str | None = None
    ref: str | None = None
    for line in path.read_text(encoding="utf-8").splitlines():
        if NET_START.match(line):
            name = None
            ref = None
            continue
        if name is None:
            match = NET_NAME.search(line)
            if match:
                name = match.group(1).lstrip("/")
                nets.setdefault(name, [])
            continue
        match = REF.search(line)
        if match:
            ref = match.group(1)
            continue
        match = PIN.search(line)
        if match and ref:
            nets[name].append(f"{ref}.{match.group(1)}")
    return nets


def sort_key(net: str) -> tuple[int, str]:
    try:
        return (ORDER.index(net), net)
    except ValueError:
        return (len(ORDER), net)


def main() -> None:
    if len(sys.argv) != 3:
        raise SystemExit("uso: netlist_table.py <netlist.net> <output.md>")

    nets = parse(Path(sys.argv[1]))
    nets.pop("", None)
    unconnected = {net: pins for net, pins in nets.items() if net.startswith("unconnected-")}
    nets = {net: pins for net, pins in nets.items() if not net.startswith("unconnected-")}
    lines = [
        "# Netlist",
        "",
        "Generato da `hardware/rev-d/scripts/netlist_table.py` (revisione D). Ogni riga elenca i piedini che stanno",
        "sullo stesso net: e' la verifica del progetto elettrico, indipendente da come e' disegnato",
        "lo schema.",
        "",
        "| Net | Piedini |",
        "|-----|---------|",
    ]
    for net in sorted(nets, key=sort_key):
        pins = ", ".join(sorted(nets[net]))
        lines.append(f"| `{net}` | {pins} |")

    if unconnected:
        pins = ", ".join(sorted(pin for pins in unconnected.values() for pin in pins))
        lines += [
            "",
            "## Piedini non collegati",
            "",
            f"{pins}.",
            "",
            "Sul connettore del Raspberry sono i pin non usati (SDA, SCL, UART, SPI e quelli oltre il",
            "ventesimo tranne 22 e 32); J7.5 e J7.6 sul PCB non sono collegati a niente e servono solo",
            "come punto di serraggio per il ponticello della modalita' B. I rele' 32.21 sono a un solo",
            "contatto NA: non hanno piedini liberi.",
        ]

    out = Path(sys.argv[2])
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"scritto {out} ({len(nets)} net)")


if __name__ == "__main__":
    main()
