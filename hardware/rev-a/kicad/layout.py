"""Genera il PCB della scheda PodereBot IO partendo dal netlist dello schema.

Il contorno e i fori sono quelli del template HAT ufficiale. I componenti strutturali (rele,
driver, connettori, condensatore di bulk) hanno una posizione scritta a mano, perche' il loro
posto dipende dalla funzione; i passivi vengono impacchettati automaticamente nello spazio
libero, cosi' nessuno si sovrappone.

Si esegue con la Python che KiCad porta con se', perche' serve il modulo pcbnew:

    "C:\\Users\\matteo\\AppData\\Local\\Programs\\KiCad\\10.0\\bin\\python.exe" layout.py

Richiede hardware/rev-a/build/netlist.net aggiornato (lo esporta build.ps1).
"""

from __future__ import annotations

import re
from pathlib import Path

import pcbnew

HERE = Path(__file__).resolve().parent
NETLIST = HERE.parent / "build" / "netlist.net"
BOARD = HERE / "poderebot-io.kicad_pcb"
FOOTPRINTS = Path(r"C:\Users\matteo\AppData\Local\Programs\KiCad\10.0\share\kicad\footprints")

# coordinate assolute: l'angolo in alto a sinistra della scheda sta qui, come nel template HAT
ORIGIN_X = 100.0
ORIGIN_Y = 44.0
BOARD_W = 65.0
BOARD_H = 56.0
CORNER_R = 3.0
EDGE_MARGIN = 0.6

HOLES = [(3.5, 3.5), (61.5, 3.5), (3.5, 52.5), (61.5, 52.5)]
HOLE_KEEPOUT_R = 3.1

# componenti con posizione decisa a mano: (x centro, y centro, rotazione)
STRUCTURAL = {
    "J1": (8.37, 4.77, -90),  # dal template HAT, non e' il centro
    "K1": (20.4, 17.0, 180),
    "K2": (41.9, 17.0, 180),
    "K3": (20.4, 31.0, 0),
    "K4": (41.9, 31.0, 0),
    "U1": (59.6, 19.7, 0),
    "J7": (4.8, 31.0, 90),
    "J2": (12.5, 51.4, 0),
    "J3": (24.3, 51.4, 0),
    "J4": (36.1, 51.4, 0),
    "J5": (47.9, 51.4, 0),
    "J6": (60.0, 40.7, 90),
    "C1": (6.5, 11.0, 0),
    "F1": (31.0, 8.5, 0),
    # le sei resistenze di pull-down stanno nella fascia libera fra J1 e i rele, due file da tre
    "R1": (42.3, 7.8, 0),
    "R2": (42.3, 10.4, 0),
    "R3": (46.0, 7.8, 0),
    "R4": (46.0, 10.4, 0),
    "R5": (49.7, 7.8, 0),
    "R6": (49.7, 10.4, 0),
    # condensatori di disaccoppiamento nella corsia fra i due rele
    "C2": (12.5, 24.0, 0),
    "C3": (16.4, 24.0, 0),
}

# dove vorremmo ogni passivo: il packer lo mette il piu' vicino possibile a questo punto
TARGETS = {
    "C4": (52.0, 44.0),
    "R12": (48.0, 44.0),
    "R13": (50.5, 44.0),
    "D6": (45.5, 44.0),
}

# i simboli di alimentazione dello schema non esistono sul PCB
SKIP = {"PWR1", "PWR2", "PWR3", "PWR4"}

NET_START = re.compile(r"^\s*\(net\s*$")
NET_NAME = re.compile(r'\(name "([^"]*)"\)')
REF = re.compile(r'\(ref "([^"]*)"\)')
PIN = re.compile(r'\(pin "([^"]*)"\)')
COMP = re.compile(r'\(comp\s*\(ref "([^"]+)"\)\s*\(value "[^"]*"\)\s*\(footprint "([^"]*)"\)', re.S)

CELL = 0.25  # passo della griglia di impacchettamento
CLEAR = 0.3  # distanza minima fra due ingombri

# Passo della griglia di instradamento di route.py (10 mil), allineata al pad 1 di J1: ogni
# footprint viene spostato di meno di 0,13 mm perche' il suo pad di riferimento ci cada sopra,
# cosi' le piste escono dritte dal centro del pad. Il riferimento e' il pad 1, salvo qui.
ROUTE_GRID_NM = 254_000
GRID_ANCHOR = {
    "D5": "2",  # il pad 1 va al piano di massa, il 2 e' quello tracciato
    # i rele' non hanno un pad 1: il riferimento e' la bobina
    "K1": "A1",
    "K2": "A1",
    "K3": "A1",
    "K4": "A1",
}


def read_netlist(path: Path):
    text = path.read_text(encoding="utf-8")
    nodes: dict[str, list[tuple[str, str]]] = {}
    footprints = {ref: fp for ref, fp in COMP.findall(text) if fp}
    name = ref = None
    for line in text.splitlines():
        if NET_START.match(line):
            name = ref = None
            continue
        if name is None:
            match = NET_NAME.search(line)
            if match:
                name = match.group(1).lstrip("/")
                nodes.setdefault(name, [])
            continue
        match = REF.search(line)
        if match:
            ref = match.group(1)
            continue
        match = PIN.search(line)
        if match and ref and name:
            nodes[name].append((ref, match.group(1)))
    return nodes, footprints


class Packer:
    """Mappa di occupazione a griglia, per posare i passivi senza sovrapposizioni."""

    def __init__(self) -> None:
        self.cols = int(BOARD_W / CELL)
        self.rows = int(BOARD_H / CELL)
        self.grid = [[False] * self.cols for _ in range(self.rows)]
        self._block_borders()

    def _block_borders(self) -> None:
        margin = int(EDGE_MARGIN / CELL)
        for r in range(self.rows):
            for c in range(self.cols):
                if r < margin or c < margin or r >= self.rows - margin or c >= self.cols - margin:
                    self.grid[r][c] = True
        for hx, hy in HOLES:
            self.block_circle(hx, hy, HOLE_KEEPOUT_R)

    def block_circle(self, cx: float, cy: float, radius: float) -> None:
        for r in range(self.rows):
            for c in range(self.cols):
                x = (c + 0.5) * CELL
                y = (r + 0.5) * CELL
                if (x - cx) ** 2 + (y - cy) ** 2 <= radius**2:
                    self.grid[r][c] = True

    def block_rect(self, x0: float, y0: float, x1: float, y1: float) -> None:
        pad = CLEAR
        c0 = max(0, int((x0 - pad) / CELL))
        c1 = min(self.cols - 1, int((x1 + pad) / CELL))
        r0 = max(0, int((y0 - pad) / CELL))
        r1 = min(self.rows - 1, int((y1 + pad) / CELL))
        for r in range(r0, r1 + 1):
            for c in range(c0, c1 + 1):
                self.grid[r][c] = True

    def find_near(self, tx: float, ty: float, width: float, height: float) -> tuple[float, float] | None:
        """Prima posizione libera piu' vicina al punto richiesto."""
        w = int((width + CLEAR) / CELL) + 1
        h = int((height + CLEAR) / CELL) + 1
        step = max(1, int(1.0 / CELL))
        best = None
        best_distance = float("inf")
        for r in range(0, self.rows - h, step):
            for c in range(0, self.cols - w, step):
                x = (c + w / 2) * CELL
                y = (r + h / 2) * CELL
                distance = (x - tx) ** 2 + (y - ty) ** 2
                if distance >= best_distance or not self._free(c, r, w, h):
                    continue
                best, best_distance = (c, r), distance
        if best is None:
            return None
        self._fill(best[0], best[1], w, h)
        return ((best[0] + w / 2) * CELL, (best[1] + h / 2) * CELL)

    def _free(self, c0: int, r0: int, w: int, h: int) -> bool:
        for r in range(r0, r0 + h):
            row = self.grid[r]
            for c in range(c0, c0 + w):
                if row[c]:
                    return False
        return True

    def _fill(self, c0: int, r0: int, w: int, h: int) -> None:
        for r in range(r0, r0 + h):
            row = self.grid[r]
            for c in range(c0, c0 + w):
                row[c] = True


def load_footprint(lib_id: str):
    lib, name = lib_id.split(":")
    fp = pcbnew.FootprintLoad(str(FOOTPRINTS / f"{lib}.pretty"), name)
    if fp is None:
        raise SystemExit(f"footprint non trovato: {lib_id}")
    fp.SetFPID(pcbnew.LIB_ID(lib, name))
    return fp


def metrics(lib_id: str, rot: float) -> tuple[float, float, float, float]:
    """Ingombro (courtyard) e centro rispetto all'origine del footprint, a una certa rotazione."""
    fp = load_footprint(lib_id)
    fp.SetPosition(pcbnew.VECTOR2I(0, 0))
    fp.SetOrientationDegrees(rot)
    poly = fp.GetCourtyard(pcbnew.F_CrtYd)
    if poly.OutlineCount():
        box = poly.BBox()
    else:
        box = fp.GetBoundingBox(False, False)
    return box.GetWidth() / 1e6, box.GetHeight() / 1e6, box.GetCenter().x / 1e6, box.GetCenter().y / 1e6


def place_centre(fp, lib_id: str, cx: float, cy: float, rot: float) -> None:
    """Posiziona il footprint con il centro del courtyard in (cx, cy)."""
    _, _, ox, oy = metrics(lib_id, rot)
    fp.SetOrientationDegrees(rot)
    fp.SetPosition(
        pcbnew.VECTOR2I(
            pcbnew.FromMM(ORIGIN_X + cx - ox),
            pcbnew.FromMM(ORIGIN_Y + cy - oy),
        )
    )


def main() -> None:
    if not NETLIST.exists():
        raise SystemExit(f"netlist mancante: {NETLIST}")

    nodes, footprints = read_netlist(NETLIST)
    pin_net = {(ref, pin): net for net, pins in nodes.items() for ref, pin in pins}

    board = pcbnew.BOARD()
    board.SetCopperLayerCount(2)
    add_edge(board)
    add_holes(board)

    nets: dict[str, pcbnew.NETINFO_ITEM] = {}
    for name in sorted(nodes):
        if name.startswith("unconnected-"):
            continue
        net = pcbnew.NETINFO_ITEM(board, name)
        board.Add(net)
        nets[name] = net

    packer = Packer()
    parts = {ref: lib for ref, lib in footprints.items() if ref not in SKIP and lib}

    # 1. strutturali, con la posizione scritta a mano
    for ref, (cx, cy, rot) in STRUCTURAL.items():
        fp = load_footprint(parts[ref])
        fp.SetReference(ref)
        board.Add(fp)
        if ref == "J1":
            # connettore montato sotto, come nel template HAT: flip prima della rotazione
            fp.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(ORIGIN_X + cx), pcbnew.FromMM(ORIGIN_Y + cy)))
            fp.Flip(fp.GetPosition(), True)
            fp.SetOrientationDegrees(rot)
            # il courtyard di un footprint flippato non si misura dal modello: lo si blocca a mano
            packer.block_rect(7.8, 0.8, 57.2, 6.4)
        else:
            place_centre(fp, parts[ref], cx, cy, rot)
            w, h = metrics(parts[ref], rot)[:2]
            packer.block_rect(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2)

    # 2. passivi, ognuno il piu' vicino possibile al punto che gli compete.
    # Se sul lato superiore non c'e' piu' posto, il passivo va sul lato inferiore.
    back = Packer()
    for fp in board.GetFootprints():
        for pad in fp.Pads():
            box = pad.GetBoundingBox()
            back.block_rect(
                box.GetX() / 1e6 - ORIGIN_X,
                box.GetY() / 1e6 - ORIGIN_Y,
                box.GetRight() / 1e6 - ORIGIN_X,
                box.GetBottom() / 1e6 - ORIGIN_Y,
            )

    rest = [ref for ref in parts if ref not in STRUCTURAL]
    missing = []
    for ref in rest:
        target = TARGETS.get(ref, (BOARD_W / 2, BOARD_H / 2))
        placed = False
        for grid, flip in ((packer, False), (back, True)):
            for rot in (0, 90):
                w, h = metrics(parts[ref], rot)[:2]
                spot = grid.find_near(target[0], target[1], w, h)
                if spot is None:
                    continue
                fp = load_footprint(parts[ref])
                fp.SetReference(ref)
                board.Add(fp)
                place_centre(fp, parts[ref], spot[0], spot[1], rot)
                if flip:
                    fp.Flip(fp.GetPosition(), True)
                placed = True
                break
            if placed:
                break
        if not placed:
            missing.append(ref)

    snap_to_route_grid(board)

    # 3. net sui pad
    for fp in board.GetFootprints():
        ref = fp.GetReference()
        for pad in fp.Pads():
            net = pin_net.get((ref, pad.GetNumber()))
            if net and not net.startswith("unconnected-"):
                pad.SetNet(nets[net])

    # 3b. I pad di massa dei footprint fitti (2x20 a passo 2,54, resistenze, DIP) non hanno
    # spazio per due razze termiche e resterebbero isolati nel piano: si collegano in pieno.
    dense = pcbnew.FromMM(3.0) ** 2
    for fp in board.GetFootprints():
        pads = list(fp.Pads())
        for pad in pads:
            if pad.GetNetname() != "GND" or len(pads) < 2:
                continue
            closest = min(
                (pad.GetPosition() - other.GetPosition()).SquaredEuclideanNorm()
                for other in pads
                if other is not pad
            )
            if closest < dense:
                pad.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_FULL)

    # 3c. Le sei resistenze stanno in due file fitte: la sigla va spostata fuori dai pad
    # della fila accanto, altrimenti finisce sopra il rame scoperto.
    for ref, y in (("R1", 6.35), ("R3", 6.35), ("R5", 6.35), ("R2", 9.1), ("R4", 9.1), ("R6", 9.1)):
        fp = board.FindFootprintByReference(ref)
        if fp is not None:
            fp.Reference().SetTextSize(pcbnew.VECTOR2I(pcbnew.FromMM(0.8), pcbnew.FromMM(0.8)))
            fp.Reference().SetPosition(
                pcbnew.VECTOR2I(fp.GetPosition().x, pcbnew.FromMM(ORIGIN_Y + y))
            )

    # 4. piano di massa sul lato B: collega da solo tutti i piedini GND
    gnd = nets.get("GND")
    if gnd is not None:
        zone = pcbnew.ZONE(board)
        zone.SetLayer(pcbnew.B_Cu)
        zone.SetNet(gnd)
        zone.SetLocalClearance(pcbnew.FromMM(0.3))
        # 0,20 invece di 0,25: fra i pad del 2x20 (passo 2,54, pad 1,7) restano 0,24 mm di rame,
        # e con 0,25 il piano si spezza in tasche isolate attorno ai piedini di massa.
        zone.SetMinThickness(pcbnew.FromMM(0.2))
        outline = zone.Outline()
        outline.NewOutline()
        inset = 0.6
        for x, y in (
            (inset, inset),
            (BOARD_W - inset, inset),
            (BOARD_W - inset, BOARD_H - inset),
            (inset, BOARD_H - inset),
        ):
            outline.Append(pcbnew.FromMM(ORIGIN_X + x), pcbnew.FromMM(ORIGIN_Y + y))
        board.Add(zone)

    pcbnew.SaveBoard(str(BOARD), board)
    pcbnew.ZONE_FILLER(board).Fill(board.Zones())
    pcbnew.SaveBoard(str(BOARD), board)
    print(f"scritto {BOARD}")
    if missing:
        print("NON POSIZIONATI: " + ", ".join(sorted(missing)))


def snap_to_route_grid(board: pcbnew.BOARD) -> None:
    """Porta il pad di riferimento di ogni footprint sulla griglia di instradamento.

    J1 resta dov'e' (lo fissa il template HAT) e definisce l'origine della griglia; i fori di
    montaggio non hanno piste.
    """
    header = board.FindFootprintByReference("J1")
    origin = header.FindPadByNumber("1").GetPosition()
    for fp in board.GetFootprints():
        ref = fp.GetReference()
        if ref == "J1" or ref.startswith("MH"):
            continue
        pad = fp.FindPadByNumber(GRID_ANCHOR.get(ref, "1"))
        if pad is None:
            continue
        pos = pad.GetPosition()
        dx = round((pos.x - origin.x) / ROUTE_GRID_NM) * ROUTE_GRID_NM + origin.x - pos.x
        dy = round((pos.y - origin.y) / ROUTE_GRID_NM) * ROUTE_GRID_NM + origin.y - pos.y
        fp.Move(pcbnew.VECTOR2I(int(dx), int(dy)))


def add_edge(board: pcbnew.BOARD) -> None:
    x0, y0 = ORIGIN_X, ORIGIN_Y
    x1, y1 = ORIGIN_X + BOARD_W, ORIGIN_Y + BOARD_H
    r = CORNER_R

    def line(xa, ya, xb, yb):
        shape = pcbnew.PCB_SHAPE(board)
        shape.SetShape(pcbnew.SHAPE_T_SEGMENT)
        shape.SetStart(pcbnew.VECTOR2I(pcbnew.FromMM(xa), pcbnew.FromMM(ya)))
        shape.SetEnd(pcbnew.VECTOR2I(pcbnew.FromMM(xb), pcbnew.FromMM(yb)))
        shape.SetLayer(pcbnew.Edge_Cuts)
        shape.SetWidth(pcbnew.FromMM(0.1))
        board.Add(shape)

    def arc(cx, cy, sx, sy, ex, ey):
        shape = pcbnew.PCB_SHAPE(board)
        shape.SetShape(pcbnew.SHAPE_T_ARC)
        shape.SetCenter(pcbnew.VECTOR2I(pcbnew.FromMM(cx), pcbnew.FromMM(cy)))
        shape.SetStart(pcbnew.VECTOR2I(pcbnew.FromMM(sx), pcbnew.FromMM(sy)))
        shape.SetEnd(pcbnew.VECTOR2I(pcbnew.FromMM(ex), pcbnew.FromMM(ey)))
        shape.SetLayer(pcbnew.Edge_Cuts)
        shape.SetWidth(pcbnew.FromMM(0.1))
        board.Add(shape)

    line(x0 + r, y0, x1 - r, y0)
    arc(x1 - r, y0 + r, x1 - r, y0, x1, y0 + r)
    line(x1, y0 + r, x1, y1 - r)
    arc(x1 - r, y1 - r, x1, y1 - r, x1 - r, y1)
    line(x1 - r, y1, x0 + r, y1)
    arc(x0 + r, y1 - r, x0 + r, y1, x0, y1 - r)
    line(x0, y1 - r, x0, y0 + r)
    arc(x0 + r, y0 + r, x0, y0 + r, x0 + r, y0)


def add_holes(board: pcbnew.BOARD) -> None:
    for index, (hx, hy) in enumerate(HOLES, start=1):
        fp = pcbnew.FootprintLoad(str(FOOTPRINTS / "MountingHole.pretty"), "MountingHole_2.7mm_M2.5")
        fp.SetReference(f"MH{index}")
        fp.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(ORIGIN_X + hx), pcbnew.FromMM(ORIGIN_Y + hy)))
        board.Add(fp)


if __name__ == "__main__":
    main()






