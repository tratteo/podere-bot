"""Verifiche geometriche del PCB della revisione B, oltre al DRC di KiCad.

- istogramma degli angoli delle piste (solo PCB_TRACE_T, le vie non hanno direzione);
- angoli fra due tratti consecutivi dello stesso net: nessuno sotto i 90 gradi;
- uscita dai pad: il primo tratto parte dal centro, e' perpendicolare al bordo del pad (o radiale
  per un pad tondo) e prosegue diritto per almeno 0,5 mm oltre il pad;
- distanza minima reale pista-piazzola (forma vera del pad, GetEffectiveShape + Collide),
  pista-pista e via-rame, in millimetri, separando i pad del 2x20.

Si esegue con la Python di KiCad:

    "C:\\Users\\matteo\\AppData\\Local\\Programs\\KiCad\\10.0\\bin\\python.exe" check_board.py [board]

Attenzione: sulle vie GetWidth() senza strato apre un dialogo modale; qui si usa sempre
GetWidth(F_Cu), e GetSize/GetShape dei pad ricevono lo strato.
"""

from __future__ import annotations

import math
import sys
from collections import Counter
from pathlib import Path

import pcbnew

BOARD = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent / "kicad" / "poderebot-io.kicad_pcb"
HEADER = "J1"
STUB = 0.5
NEAR = 2.0  # oltre questa distanza (mm, fra gli ingombri) la coppia non interessa
NM = 1e6


def mm(v: int) -> float:
    return v / NM


def min_distance(a, b, limit_nm: int) -> float | None:
    """Distanza minima fra due forme, per bisezione su Collide (precisione 1 um)."""
    if a.Collide(b, 0):
        return 0.0
    if not a.Collide(b, limit_nm):
        return None
    lo, hi = 0, limit_nm
    while hi - lo > 1000:
        mid = (lo + hi) // 2
        if a.Collide(b, mid):
            hi = mid
        else:
            lo = mid
    return hi / NM


def main() -> None:
    board = pcbnew.LoadBoard(str(BOARD))
    tracks = [t for t in board.GetTracks() if t.Type() == pcbnew.PCB_TRACE_T]
    vias = [t for t in board.GetTracks() if t.Type() == pcbnew.PCB_VIA_T]
    pads = [p for fp in board.GetFootprints() for p in fp.Pads()]

    # ---- angoli
    hist = Counter()
    for t in tracks:
        s, e = t.GetStart(), t.GetEnd()
        hist[round(math.degrees(math.atan2(e.y - s.y, e.x - s.x)) % 180.0, 3)] += 1
    print("angoli delle piste: " + ", ".join(f"{a:g} gradi x{n}" for a, n in sorted(hist.items())))
    bad = [a for a in hist if a not in (0.0, 45.0, 90.0, 135.0)]
    print(f"  angoli fuori da 0/45/90/135: {len(bad)}")

    ends: dict[tuple[str, int, int, int], list[tuple[float, float]]] = {}
    for t in tracks:
        s, e = t.GetStart(), t.GetEnd()
        for p, q in ((s, e), (e, s)):
            ends.setdefault((t.GetNetname(), t.GetLayer(), p.x, p.y), []).append((q.x - p.x, q.y - p.y))
    sharp = 0
    worst = 180.0
    for key, dirs in ends.items():
        for i in range(len(dirs)):
            for j in range(i + 1, len(dirs)):
                (ax, ay), (bx, by) = dirs[i], dirs[j]
                cos = (ax * bx + ay * by) / (math.hypot(ax, ay) * math.hypot(bx, by))
                angle = math.degrees(math.acos(max(-1.0, min(1.0, cos))))
                worst = min(worst, angle)
                if angle < 90.0 - 1e-6:
                    sharp += 1
    print(f"  angolo minimo fra due tratti che si toccano: {worst:.1f} gradi, sotto i 90: {sharp}")

    # ---- uscite dai pad
    exits = 0
    exit_bad = []
    shortest = float("inf")
    for pad in pads:
        if not pad.GetNetname():
            continue
        c = pad.GetPosition()
        layer = pcbnew.F_Cu if pad.IsOnLayer(pcbnew.F_Cu) else pcbnew.B_Cu
        size = pad.GetSize(layer)
        circle = pad.GetShape(layer) == pcbnew.PAD_SHAPE_CIRCLE
        rot = math.radians(pad.GetOrientation().AsDegrees())
        for t in tracks:
            if t.GetNetname() != pad.GetNetname() or not pad.IsOnLayer(t.GetLayer()):
                continue
            s, e = t.GetStart(), t.GetEnd()
            if (s.x, s.y) == (c.x, c.y):
                far = e
            elif (e.x, e.y) == (c.x, c.y):
                far = s
            else:
                continue
            exits += 1
            dx, dy = mm(far.x - c.x), mm(far.y - c.y)
            length = math.hypot(dx, dy)
            ux, uy = dx / length, dy / length
            along = ux * math.cos(rot) - uy * math.sin(rot)
            across = ux * math.sin(rot) + uy * math.cos(rot)
            if circle:
                extent = mm(size.x) / 2.0
                perpendicular = True
            else:
                limits = []
                if abs(along) > 1e-9:
                    limits.append(mm(size.x) / 2.0 / abs(along))
                if abs(across) > 1e-9:
                    limits.append(mm(size.y) / 2.0 / abs(across))
                extent = min(limits)
                perpendicular = abs(abs(along) - 1.0) < 1e-6 or abs(abs(across) - 1.0) < 1e-6
            beyond = length - extent
            shortest = min(shortest, beyond)
            if not perpendicular or beyond < STUB - 1e-6:
                exit_bad.append(f"{pad.GetParentFootprint().GetReference()}.{pad.GetNumber()} ({beyond:.2f} mm)")
    print(f"uscite dai pad: {exits}, tratto diritto minimo oltre il pad {shortest:.3f} mm, fuori regola: {len(exit_bad)}")
    for item in exit_bad[:10]:
        print("  " + item)

    # ---- distanze
    def pad_box(p):
        return p.GetBoundingBox()

    worst_pad = (float("inf"), "")
    worst_header = (float("inf"), "")
    limit = pcbnew.FromMM(NEAR)
    for t in tracks:
        layer = t.GetLayer()
        tshape = t.GetEffectiveShape(layer)
        tbox = t.GetBoundingBox()
        tbox.Inflate(limit)
        for p in pads:
            if not p.IsOnLayer(layer) or (p.GetNetname() and p.GetNetname() == t.GetNetname()):
                continue
            if not tbox.Intersects(pad_box(p)):
                continue
            d = min_distance(tshape, p.GetEffectiveShape(layer), limit)
            if d is None:
                continue
            name = f"{t.GetNetname()} / {p.GetParentFootprint().GetReference()}.{p.GetNumber()} ({p.GetNetname() or 'libero'})"
            if p.GetParentFootprint().GetReference() == HEADER:
                worst_header = min(worst_header, (d, name))
            else:
                worst_pad = min(worst_pad, (d, name))
    print(f"pista-piazzola minima: {worst_pad[0]:.3f} mm ({worst_pad[1]})")
    print(f"pista-piazzola minima verso il 2x20: {worst_header[0]:.3f} mm ({worst_header[1]})")

    worst_track = (float("inf"), "")
    for i, a in enumerate(tracks):
        abox = a.GetBoundingBox()
        abox.Inflate(limit)
        ashape = a.GetEffectiveShape(a.GetLayer())
        for b in tracks[i + 1 :]:
            if b.GetLayer() != a.GetLayer() or b.GetNetname() == a.GetNetname():
                continue
            if not abox.Intersects(b.GetBoundingBox()):
                continue
            d = min_distance(ashape, b.GetEffectiveShape(b.GetLayer()), limit)
            if d is not None:
                worst_track = min(worst_track, (d, f"{a.GetNetname()} / {b.GetNetname()}"))
    print(f"pista-pista minima: {worst_track[0]:.3f} mm ({worst_track[1]})")

    worst_via = (float("inf"), "")
    for v in vias:
        vbox = v.GetBoundingBox()
        vbox.Inflate(limit)
        for layer in (pcbnew.F_Cu, pcbnew.B_Cu):
            vshape = v.GetEffectiveShape(layer)
            for t in tracks:
                if t.GetLayer() != layer or t.GetNetname() == v.GetNetname() or not vbox.Intersects(t.GetBoundingBox()):
                    continue
                d = min_distance(vshape, t.GetEffectiveShape(layer), limit)
                if d is not None:
                    worst_via = min(worst_via, (d, f"via {v.GetNetname()} / pista {t.GetNetname()}"))
            for p in pads:
                if not p.IsOnLayer(layer) or p.GetNetname() == v.GetNetname() or not vbox.Intersects(p.GetBoundingBox()):
                    continue
                d = min_distance(vshape, p.GetEffectiveShape(layer), limit)
                if d is not None:
                    worst_via = min(worst_via, (d, f"via {v.GetNetname()} / {p.GetParentFootprint().GetReference()}.{p.GetNumber()}"))
    print(f"via-rame minima: {worst_via[0]:.3f} mm ({worst_via[1]})")
    widths = Counter(round(mm(t.GetWidth()), 3) for t in tracks)  # PCB_TRACE_T: nessuno strato
    print("larghezze: " + ", ".join(f"{w} mm x{n}" for w, n in sorted(widths.items())))
    print("vie: " + ", ".join(f"{d}/{h} mm x{n}" for (d, h), n in Counter(
        (round(mm(v.GetWidth(pcbnew.F_Cu)), 3), round(mm(v.GetDrillValue()), 3)) for v in vias).items()))
    blen = sum(mm(t.GetLength()) for t in tracks if t.GetLayer() == pcbnew.B_Cu)
    print(f"piste su B.Cu: {sum(1 for t in tracks if t.GetLayer() == pcbnew.B_Cu)} tratti, {blen:.1f} mm")


if __name__ == "__main__":
    main()
