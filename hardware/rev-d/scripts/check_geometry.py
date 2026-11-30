"""Verifiche meccaniche del PCB della revisione D.

Controlla, con i numeri e non a occhio:

- il contorno e' 80,0 x 60,0 mm;
- i quattro fori M2,5 stanno sul passo 58 x 49 e alla stessa distanza dal pad 1 di J1 della
  revisione B (4,87 / 1,27 sull'angolo in alto a sinistra);
- il Raspberry sta dentro la scheda come previsto (Pi spostato di 15 mm dal bordo sinistro):
  il bordo destro della scheda cade a 65 mm dal bordo del Pi, cioe' circa 0,6 mm prima della
  presa Ethernet (65,6 mm; le USB cominciano a 70); il bordo inferiore cade 4 mm oltre il lato
  del Pi con micro-USB e HDMI;
- nessun pad passante sopra l'header PoE del Pi, le cui code toccherebbero i suoi piedini;
- nessuna pista o via entro 3 mm dal centro dei fori di fissaggio, dove poggiano i distanziali;
- l'aria fra due corpi di relè, in orizzontale e in verticale;
- gli ingombri (courtyard) stanno dentro il contorno.

Si esegue con la Python di KiCad:

    "C:\\Users\\matteo\\AppData\\Local\\Programs\\KiCad\\10.0\\bin\\python.exe" check_geometry.py [board]
"""

from __future__ import annotations

import sys
from pathlib import Path

import pcbnew

BOARD = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent / "kicad" / "poderebot-io.kicad_pcb"
NM = 1e6

# riferimento del Pi: il suo bordo sinistro (lato micro-SD) e quello superiore (lato micro-USB)
PI_LEFT = 15.0      # il Pi comincia 15 mm dentro il bordo sinistro della scheda
PI_WIDTH = 85.0
PI_DEPTH = 56.0
ETH_START = 65.6    # la presa Ethernet del Pi comincia 65,6 mm dal suo bordo sinistro (85 - 21,5 + 2,1)
# header PoE del Pi (template HAT di KiCad): x 59..64, y 7,14..12,14 nel riferimento del Pi
POE = (59.0, 7.14, 64.0, 12.14)
# distanziale esagonale da 5 mm: 2,89 mm dal centro allo spigolo (vedi STANDOFF_KEEPOUT in route.py)
STANDOFF_KEEPOUT = 3.0


def point_segment(px: float, py: float, ax: float, ay: float, bx: float, by: float) -> float:
    dx, dy = bx - ax, by - ay
    length2 = dx * dx + dy * dy
    t = 0.0 if length2 == 0.0 else max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / length2))
    return ((px - ax - t * dx) ** 2 + (py - ay - t * dy) ** 2) ** 0.5

# revisione B: pad 1 di J1 in (8,37; 4,77), fori sul passo 58 x 49
REV_B_PAD1 = (8.37, 4.77)
REV_B_HOLES = [(3.5, 3.5), (61.5, 3.5), (3.5, 52.5), (61.5, 52.5)]
REV_C_PAD1 = (23.37, 4.77)


def main() -> None:
    board = pcbnew.LoadBoard(str(BOARD))

    xs, ys = [], []
    widths = []
    for item in board.GetDrawings():
        if item.GetLayer() != pcbnew.Edge_Cuts:
            continue
        box = item.GetBoundingBox()
        xs += [box.GetX() / NM, box.GetRight() / NM]
        ys += [box.GetY() / NM, box.GetBottom() / NM]
        widths.append(item.GetWidth() / NM)
    # il bounding box comprende la larghezza del tratto: il contorno e' la mezzeria
    edge = max(widths) / 2.0
    x0, x1, y0, y1 = min(xs) + edge, max(xs) - edge, min(ys) + edge, max(ys) - edge
    print(f"contorno: {x1 - x0:.2f} x {y1 - y0:.2f} mm")

    holes = []
    for fp in board.GetFootprints():
        if fp.GetReference().startswith("MH"):
            pos = fp.GetPosition()
            holes.append((pos.x / NM - x0, pos.y / NM - y0))
    holes.sort()
    print("fori: " + ", ".join(f"({x:.2f};{y:.2f})" for x, y in holes))
    gap_x = max(h[0] for h in holes) - min(h[0] for h in holes)
    gap_y = max(h[1] for h in holes) - min(h[1] for h in holes)
    print(f"passo fori: {gap_x:.2f} x {gap_y:.2f} mm")

    j1 = board.FindFootprintByReference("J1")
    p1 = j1.FindPadByNumber("1").GetPosition()
    pad1 = (p1.x / NM - x0, p1.y / NM - y0)
    print(f"pad 1 di J1: ({pad1[0]:.2f};{pad1[1]:.2f})")
    now = sorted((round(h[0] - pad1[0], 2), round(h[1] - pad1[1], 2)) for h in holes)
    before = sorted((round(h[0] - REV_B_PAD1[0], 2), round(h[1] - REV_B_PAD1[1], 2)) for h in REV_B_HOLES)
    print(f"  fori - pad 1: {now}")
    print(f"  revisione B:  {before}  -> {'identico' if now == before else 'DIVERSO'}")

    # il Pi, nel riferimento della scheda
    pi_right = PI_LEFT + PI_WIDTH
    print(f"Pi: x {PI_LEFT:.1f}..{pi_right:.1f} (la scheda finisce a {x1 - x0:.1f})")
    print(f"presa Ethernet del Pi: da x {PI_LEFT + ETH_START:.1f}; bordo scheda a {x1 - x0:.1f} -> "
          f"{PI_LEFT + ETH_START - (x1 - x0):.1f} mm di margine")
    print(f"Pi: y 0..{PI_DEPTH:.1f}; la scheda arriva a y {y1 - y0:.1f} -> "
          f"{y1 - y0 - PI_DEPTH:.1f} mm oltre il lato con micro-USB e HDMI")

    # pad passanti sopra l'header PoE: la loro coda saldata scende verso i piedini PoE
    px0, py0, px1, py1 = POE[0] + PI_LEFT, POE[1], POE[2] + PI_LEFT, POE[3]
    over = []
    for fp in board.GetFootprints():
        for pad in fp.Pads():
            if pad.GetAttribute() != pcbnew.PAD_ATTRIB_PTH:
                continue
            pos = pad.GetPosition()
            r = max(pad.GetSize(pcbnew.F_Cu).x, pad.GetSize(pcbnew.F_Cu).y) / NM / 2.0
            x, y = pos.x / NM - x0, pos.y / NM - y0
            if x + r > px0 and x - r < px1 and y + r > py0 and y - r < py1:
                over.append(f"{fp.GetReference()}.{pad.GetNumber()} ({x:.2f};{y:.2f})")
    print(f"pad passanti sopra l'header PoE (x {px0:.1f}..{px1:.1f}, y {py0:.2f}..{py1:.2f}): " + ("nessuno" if not over else ", ".join(over)))

    # rame tracciato sotto i distanziali: bordo di piste e vie ad almeno STANDOFF_KEEPOUT dal centro
    # dei fori. Sulle vie GetWidth() vuole lo strato, senza apre un dialogo modale.
    near = []
    for track in board.GetTracks():
        if track.Type() == pcbnew.PCB_VIA_T:
            pos = track.GetPosition()
            pts = [(pos.x / NM - x0, pos.y / NM - y0)] * 2
            half = track.GetWidth(pcbnew.F_Cu) / NM / 2.0
        else:
            s, e = track.GetStart(), track.GetEnd()
            pts = [(s.x / NM - x0, s.y / NM - y0), (e.x / NM - x0, e.y / NM - y0)]
            half = track.GetWidth() / NM / 2.0
        for hx, hy in holes:
            d = point_segment(hx, hy, *pts[0], *pts[1]) - half
            near.append((d, track.GetNetname(), hx, hy))
    worst = min(near)
    verdict = "ok" if worst[0] >= STANDOFF_KEEPOUT - 0.01 else "TROPPO VICINO"
    print(f"rame tracciato piu' vicino a un foro di fissaggio: {worst[0]:.2f} mm ({worst[1]}, foro ({worst[2]:.1f};{worst[3]:.1f})), "
          f"minimo {STANDOFF_KEEPOUT:.1f} -> {verdict}")

    # aria fra i rele'
    relays = {}
    for fp in board.GetFootprints():
        if not fp.GetReference().startswith("K"):
            continue
        cy = fp.GetCourtyard(pcbnew.F_CrtYd)
        box = cy.BBox()
        relays[fp.GetReference()] = (
            box.GetX() / NM - x0,
            box.GetY() / NM - y0,
            box.GetRight() / NM - x0,
            box.GetBottom() / NM - y0,
        )
    ordered = sorted(relays.items(), key=lambda kv: (kv[1][0], kv[1][1]))
    print("rele' (courtyard):")
    for ref, (ax, ay, bx, by) in ordered:
        print(f"  {ref}: x {ax:.2f}..{bx:.2f}  y {ay:.2f}..{by:.2f}  ({bx - ax:.2f} x {by - ay:.2f})")
    gaps = []
    for i, (ra, a) in enumerate(ordered):
        for rb, b in ordered[i + 1 :]:
            dx = max(b[0] - a[2], a[0] - b[2])
            dy = max(b[1] - a[3], a[1] - b[3])
            if dx < 0 and dy < 0:
                gaps.append((ra, rb, -1.0, -1.0))
                continue
            if dx >= 0 and dy < 0:
                gaps.append((ra, rb, dx, 0.0))
            elif dy >= 0 and dx < 0:
                gaps.append((ra, rb, 0.0, dy))
    air = [g for g in gaps if g[2] >= 0]
    if air:
        print(f"aria minima fra due corpi di rele': {min(min(g[2], g[3]) if min(g[2], g[3]) > 0 else max(g[2], g[3]) for g in air):.2f} mm")
    worst = min(air, key=lambda g: g[2] + g[3])
    print(f"  coppia piu' vicina: {worst[0]}/{worst[1]}  dx {worst[2]:.2f}  dy {worst[3]:.2f}")

    outside = []
    for fp in board.GetFootprints():
        cy = fp.GetCourtyard(pcbnew.B_CrtYd if fp.IsFlipped() else pcbnew.F_CrtYd)
        box = cy.BBox() if cy.OutlineCount() else fp.GetBoundingBox(False)
        left, top = box.GetX() / NM - x0, box.GetY() / NM - y0
        right, bottom = box.GetRight() / NM - x0, box.GetBottom() / NM - y0
        if left < -0.01 or top < -0.01 or right > (x1 - x0) + 0.01 or bottom > (y1 - y0) + 0.01:
            outside.append(f"{fp.GetReference()} ({left:.2f},{top:.2f})-({right:.2f},{bottom:.2f})")
    print("ingombri fuori dal contorno: " + ("nessuno" if not outside else ", ".join(outside)))


if __name__ == "__main__":
    main()
