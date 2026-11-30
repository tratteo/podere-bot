"""Diagnostica: perche' un net non si traccia. Carica il PCB gia' posizionato e prova un net solo."""

from __future__ import annotations

import sys
from pathlib import Path

import pcbnew

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "kicad"))
import route  # noqa: E402

board = pcbnew.LoadBoard(str(route.BOARD))
pads = [route.Pad(i, p) for i, p in enumerate(p for fp in board.GetFootprints() for p in fp.Pads())]
header_pad = next(p for fp in board.GetFootprints() if fp.GetReference() == route.HEADER for p in fp.Pads() if p.GetNumber() == "1")
hp = header_pad.GetPosition()
grid = route.Grid((hp.x - pcbnew.FromMM(route.ORIGIN_X)) % route.PITCH_NM, (hp.y - pcbnew.FromMM(route.ORIGIN_Y)) % route.PITCH_NM)
base = route.Field(grid)
for pad in pads:
    base.pad(pad, route.CLEARANCE - route.HEADER_CLEARANCE if pad.header else 0.0)

nets: dict[str, list[route.Pad]] = {}
for pad in pads:
    if pad.net:
        nets.setdefault(pad.net, []).append(pad)

router = route.Router(board, grid, pads, base.copy())
for name in sys.argv[1:]:
    group = nets.get(name) or nets.get("/" + name)
    if not group:
        print(name, "net assente")
        continue
    print(f"=== {name}: {[p.name() for p in group]}")
    for a in group:
        for b in group:
            if a is b:
                continue
            st = router.stub_options(a, a.net, 0.0)
            gl = router.stub_options(b, b.net, 0.0)
            print(f"  {a.name()} -> {b.name()}: uscite {len(st)} / {len(gl)}, dirs {router.free_dirs(a)} / {router.free_dirs(b)}")
            if st and gl:
                found = router.search(a.net, a, b, 0.0)
                print("     A*:", "trovato" if found else "nessun percorso")
