"""Traccia le piste della scheda PodereBot IO.

Carica `poderebot-io.kicad_pcb`, cancella le piste gia' presenti (cosi' lo script si puo'
rilanciare) e ricostruisce tutti i collegamenti con un instradamento a griglia, deterministico.
Le piste vivono qui dentro: il PCB e' il risultato, non la fonte.

Regole: due strati, GND resta il piano su B.Cu e non viene tracciato (solo qualche via di
cucitura per i pad SMD); segnali su F.Cu, B.Cu usato solo dove serve e con un costo maggiore;
piste 0,25 mm (0,5 mm per +5V e +5V_PI); vie 0,6/0,3 mm. La spaziatura cercata e' 0,3 mm e il
router ci resta sopra dove puo'; nei canali da 0,84 mm fra i pad del 2x20 (passo 2,54, pad 1,7)
0,3 non entra con una pista da 0,25 e scende al minimo del netclass, 0,2 mm.

Si esegue con la Python che KiCad porta con se', perche' serve il modulo pcbnew:

    "C:\\Users\\matteo\\AppData\\Local\\Programs\\KiCad\\10.0\\bin\\python.exe" route.py
"""

from __future__ import annotations

import heapq
import math
from array import array
from pathlib import Path

import pcbnew

HERE = Path(__file__).resolve().parent
BOARD = HERE / "poderebot-io.kicad_pcb"

# coordinate assolute: l'angolo in alto a sinistra della scheda, come in layout.py
ORIGIN_X = 100.0
ORIGIN_Y = 44.0
BOARD_W = 65.0
BOARD_H = 56.0
CORNER_R = 3.0

PITCH = 0.25
NX = int(round(BOARD_W / PITCH)) + 1
NY = int(round(BOARD_H / PITCH)) + 1
NXY = NX * NY

F = 0
B = 1

TRACK_W = 0.25
POWER_W = 0.5
POWER_NETS = {"+5V", "+5V_PI"}
CLEARANCE = 0.3  # obiettivo, dove c'e' spazio
MIN_CLEARANCE = 0.2  # regola del netclass: sotto non si scende mai
TIGHT_COST = 0.8  # mm di penalita' per ogni passo sotto la spaziatura obiettivo
VIA_DIAM = 0.6
VIA_DRILL = 0.3
EDGE_CLEAR = 0.5
EPS = 0.04  # margine contro la discretizzazione della griglia

MAX_GAP = 1.2  # oltre questa distanza un punto e' libero per qualsiasi pista
B_CU_COST = 3.5  # il piano di massa costa: preferire F.Cu
VIA_COST = 4.0

DIRS = (
    (1, 0, 1.0),
    (-1, 0, 1.0),
    (0, 1, 1.0),
    (0, -1, 1.0),
    (1, 1, math.sqrt(2.0)),
    (1, -1, math.sqrt(2.0)),
    (-1, 1, math.sqrt(2.0)),
    (-1, -1, math.sqrt(2.0)),
)


def inside_distance(x: float, y: float) -> float:
    """Distanza dal bordo scheda (positiva dentro), contorno con angoli arrotondati."""
    qx = abs(x - BOARD_W / 2.0) - (BOARD_W / 2.0 - CORNER_R)
    qy = abs(y - BOARD_H / 2.0) - (BOARD_H / 2.0 - CORNER_R)
    outside = math.hypot(max(qx, 0.0), max(qy, 0.0))
    signed = outside + min(max(qx, qy), 0.0) - CORNER_R
    return -signed


def track_width(net: str) -> float:
    return POWER_W if net in POWER_NETS else TRACK_W


class Field:
    """Distanza, per ogni punto della griglia, dal rame piu' vicino non appartenente al net."""

    def __init__(self) -> None:
        self.gap = [array("f", [MAX_GAP]) * NXY for _ in range(2)]

    def circle(self, cx: float, cy: float, radius: float, layer: int) -> None:
        gap = self.gap[layer]
        reach = radius + MAX_GAP
        i0 = max(0, int((cx - reach) / PITCH))
        i1 = min(NX - 1, int((cx + reach) / PITCH) + 1)
        j0 = max(0, int((cy - reach) / PITCH))
        j1 = min(NY - 1, int((cy + reach) / PITCH) + 1)
        for j in range(j0, j1 + 1):
            dy = j * PITCH - cy
            base = j * NX
            for i in range(i0, i1 + 1):
                dx = i * PITCH - cx
                d = math.hypot(dx, dy) - radius
                if d < 0.0:
                    d = 0.0
                if d < gap[base + i]:
                    gap[base + i] = d

    def rect(self, cx: float, cy: float, sx: float, sy: float, angle: float, layer: int) -> None:
        gap = self.gap[layer]
        reach = math.hypot(sx, sy) / 2.0 + MAX_GAP
        i0 = max(0, int((cx - reach) / PITCH))
        i1 = min(NX - 1, int((cx + reach) / PITCH) + 1)
        j0 = max(0, int((cy - reach) / PITCH))
        j1 = min(NY - 1, int((cy + reach) / PITCH) + 1)
        a = math.radians(angle)
        ca, sa = math.cos(a), math.sin(a)
        hx, hy = sx / 2.0, sy / 2.0
        for j in range(j0, j1 + 1):
            dy = j * PITCH - cy
            base = j * NX
            for i in range(i0, i1 + 1):
                dx = i * PITCH - cx
                lx = dx * ca + dy * sa
                ly = -dx * sa + dy * ca
                ex = abs(lx) - hx
                ey = abs(ly) - hy
                if ex < 0.0:
                    ex = 0.0
                if ey < 0.0:
                    ey = 0.0
                d = math.hypot(ex, ey)
                if d < gap[base + i]:
                    gap[base + i] = d

    def segment(self, x1: float, y1: float, x2: float, y2: float, width: float, layer: int) -> None:
        gap = self.gap[layer]
        half = width / 2.0
        reach = half + MAX_GAP
        i0 = max(0, int((min(x1, x2) - reach) / PITCH))
        i1 = min(NX - 1, int((max(x1, x2) + reach) / PITCH) + 1)
        j0 = max(0, int((min(y1, y2) - reach) / PITCH))
        j1 = min(NY - 1, int((max(y1, y2) + reach) / PITCH) + 1)
        dx, dy = x2 - x1, y2 - y1
        length2 = dx * dx + dy * dy
        for j in range(j0, j1 + 1):
            py = j * PITCH - y1
            base = j * NX
            for i in range(i0, i1 + 1):
                px = i * PITCH - x1
                if length2 > 0.0:
                    t = (px * dx + py * dy) / length2
                    if t < 0.0:
                        t = 0.0
                    elif t > 1.0:
                        t = 1.0
                    ex = px - t * dx
                    ey = py - t * dy
                else:
                    ex, ey = px, py
                d = math.hypot(ex, ey) - half
                if d < 0.0:
                    d = 0.0
                if d < gap[base + i]:
                    gap[base + i] = d


def pad_layers(pad) -> tuple[int, ...]:
    layers = []
    if pad.IsOnLayer(pcbnew.F_Cu):
        layers.append(F)
    if pad.IsOnLayer(pcbnew.B_Cu):
        layers.append(B)
    if not layers:
        # foro non metallizzato: nessun rame, ma la pista deve starne lontana
        layers = [F, B]
    return tuple(layers)


def pad_geom(pad):
    pos = pad.GetPosition()
    cx = pcbnew.ToMM(pos.x) - ORIGIN_X
    cy = pcbnew.ToMM(pos.y) - ORIGIN_Y
    size = pad.GetSize()
    sx = pcbnew.ToMM(size.x)
    sy = pcbnew.ToMM(size.y)
    if pad.GetShape() == pcbnew.PAD_SHAPE_CIRCLE:
        return ("circle", cx, cy, sx / 2.0, 0.0, 0.0)
    return ("rect", cx, cy, sx, sy, pad.GetOrientation().AsDegrees())


def pad_distance(geom, px: float, py: float) -> float:
    if geom[0] == "circle":
        return math.hypot(px - geom[1], py - geom[2]) - geom[3]
    _, cx, cy, sx, sy, angle = geom
    a = math.radians(angle)
    ca, sa = math.cos(a), math.sin(a)
    dx, dy = px - cx, py - cy
    lx = dx * ca + dy * sa
    ly = -dx * sa + dy * ca
    ex = max(abs(lx) - sx / 2.0, 0.0)
    ey = max(abs(ly) - sy / 2.0, 0.0)
    return math.hypot(ex, ey)


def mark_pad(field: Field, pad) -> None:
    geom = pad_geom(pad)
    for layer in pad_layers(pad):
        if geom[0] == "circle":
            field.circle(geom[1], geom[2], geom[3], layer)
        else:
            field.rect(geom[1], geom[2], geom[3], geom[4], geom[5], layer)


class Router:
    def __init__(self, board) -> None:
        self.board = board
        self.tracks: list[tuple[str, int, float, float, float, float, float]] = []
        self.vias: list[tuple[str, float, float]] = []

    # ---- raccolta dei net -------------------------------------------------

    def collect_pads(self) -> dict[str, list]:
        pads: dict[str, list] = {}
        for fp in self.board.GetFootprints():
            for pad in fp.Pads():
                name = pad.GetNetname()
                if not name:
                    continue
                pads.setdefault(name, []).append(pad)
        return pads

    def build_field(self, net: str) -> Field:
        field = Field()
        for fp in self.board.GetFootprints():
            for pad in fp.Pads():
                if pad.GetNetname() == net:
                    continue
                mark_pad(field, pad)
        for name, layer, x1, y1, x2, y2, width in self.tracks:
            if name == net:
                continue
            field.segment(x1, y1, x2, y2, width, layer)
        for name, x, y in self.vias:
            if name == net:
                continue
            field.circle(x, y, VIA_DIAM / 2.0, F)
            field.circle(x, y, VIA_DIAM / 2.0, B)
        return field

    # ---- griglia ----------------------------------------------------------

    @staticmethod
    def pad_nodes(pad) -> list[int]:
        geom = pad_geom(pad)
        reach = 0.0
        if geom[0] == "circle":
            reach = geom[3]
        else:
            reach = math.hypot(geom[3], geom[4]) / 2.0
        i0 = max(0, int((geom[1] - reach) / PITCH) - 1)
        i1 = min(NX - 1, int((geom[1] + reach) / PITCH) + 1)
        j0 = max(0, int((geom[2] - reach) / PITCH) - 1)
        j1 = min(NY - 1, int((geom[2] + reach) / PITCH) + 1)
        cells = []
        layers = pad_layers(pad)
        for j in range(j0, j1 + 1):
            for i in range(i0, i1 + 1):
                if pad_distance(geom, i * PITCH, j * PITCH) <= 0.0:
                    for layer in layers:
                        cells.append(layer * NXY + j * NX + i)
        if not cells:
            i = min(max(int(round(geom[1] / PITCH)), 0), NX - 1)
            j = min(max(int(round(geom[2] / PITCH)), 0), NY - 1)
            for layer in layers:
                cells.append(layer * NXY + j * NX + i)
        return cells

    @staticmethod
    def chamfer(seeds) -> array:
        """Distanza in celle dal punto seme piu' vicino (8 connessioni, passo 1 e 1,414)."""
        big = 1e6
        dist = array("d", [big]) * NXY
        for i, j in seeds:
            dist[j * NX + i] = 0.0
        for j in range(NY):
            base = j * NX
            up = base - NX
            for i in range(NX):
                v = dist[base + i]
                if i:
                    w = dist[base + i - 1] + 1.0
                    if w < v:
                        v = w
                if j:
                    w = dist[up + i] + 1.0
                    if w < v:
                        v = w
                    if i:
                        w = dist[up + i - 1] + 1.4142136
                        if w < v:
                            v = w
                    if i + 1 < NX:
                        w = dist[up + i + 1] + 1.4142136
                        if w < v:
                            v = w
                dist[base + i] = v
        for j in range(NY - 1, -1, -1):
            base = j * NX
            down = base + NX
            for i in range(NX - 1, -1, -1):
                v = dist[base + i]
                if i + 1 < NX:
                    w = dist[base + i + 1] + 1.0
                    if w < v:
                        v = w
                if j + 1 < NY:
                    w = dist[down + i] + 1.0
                    if w < v:
                        v = w
                    if i + 1 < NX:
                        w = dist[down + i + 1] + 1.4142136
                        if w < v:
                            v = w
                    if i:
                        w = dist[down + i - 1] + 1.4142136
                        if w < v:
                            v = w
                dist[base + i] = v
        return dist

    def search(self, field: Field, starts, goal, width: float, h, limit=None, via=True):
        """A* sulla griglia. goal e' un insieme di nodi oppure un predicato."""
        need = MIN_CLEARANCE + width / 2.0 + EPS
        target = CLEARANCE + width / 2.0 + EPS
        via_need = CLEARANCE + VIA_DIAM / 2.0 + EPS
        inf = float("inf")
        gscore = array("d", [inf]) * (2 * NXY)
        prev = array("i", [-1]) * (2 * NXY)
        heap: list[tuple[float, int, int, float]] = []
        counter = 0
        is_set = isinstance(goal, (set, frozenset))
        for node in starts:
            if gscore[node] == 0.0:
                continue
            gscore[node] = 0.0
            rest = node % NXY
            j, i = divmod(rest, NX)
            hh = h[rest] * PITCH if h is not None else 0.0
            heapq.heappush(heap, (hh, counter, node, 0.0))
            counter += 1
        gap_f, gap_b = field.gap
        while heap:
            _, _, node, g = heapq.heappop(heap)
            if g > gscore[node]:
                continue
            if (node in goal) if is_set else goal(node):
                path = [node]
                while prev[node] != -1:
                    node = prev[node]
                    path.append(node)
                path.reverse()
                return path
            if limit is not None and g > limit:
                continue
            layer = node // NXY
            rest = node % NXY
            j, i = divmod(rest, NX)
            gap = gap_f if layer == F else gap_b
            base_cost = g
            for di, dj, step in DIRS:
                ni = i + di
                nj = j + dj
                if ni < 0 or nj < 0 or ni >= NX or nj >= NY:
                    continue
                k = nj * NX + ni
                if gap[k] < need:
                    continue
                if inside_distance(ni * PITCH, nj * PITCH) < EDGE_CLEAR:
                    continue
                if di and dj:
                    if gap[j * NX + ni] < need or gap[nj * NX + i] < need:
                        continue
                ng = base_cost + step * PITCH * (B_CU_COST if layer == B else 1.0)
                if gap[k] < target:
                    ng += TIGHT_COST
                nnode = layer * NXY + k
                if ng < gscore[nnode]:
                    gscore[nnode] = ng
                    prev[nnode] = node
                    hh = h[k] * PITCH if h is not None else 0.0
                    heapq.heappush(heap, (ng + hh, counter, nnode, ng))
                    counter += 1
            if via and gap[rest] >= via_need:
                other = B if layer == F else F
                ogap = gap_b if other == B else gap_f
                if ogap[rest] >= via_need and inside_distance(i * PITCH, j * PITCH) >= EDGE_CLEAR + VIA_DIAM / 2.0:
                    nnode = other * NXY + rest
                    ng = base_cost + VIA_COST
                    if ng < gscore[nnode]:
                        gscore[nnode] = ng
                        prev[nnode] = node
                        hh = h[rest] * PITCH if h is not None else 0.0
                        heapq.heappush(heap, (ng + hh, counter, nnode, ng))
                        counter += 1
        return None

    # ---- geometria del percorso -------------------------------------------

    def segment_ok(self, p, q, layer: int, need: float, field: Field) -> bool:
        x1, y1 = p
        x2, y2 = q
        length = math.hypot(x2 - x1, y2 - y1)
        steps = max(1, int(length / 0.1))
        gap = field.gap[layer]
        for s in range(steps + 1):
            t = s / steps
            x = x1 + (x2 - x1) * t
            y = y1 + (y2 - y1) * t
            i = min(max(int(round(x / PITCH)), 0), NX - 1)
            j = min(max(int(round(y / PITCH)), 0), NY - 1)
            if gap[j * NX + i] < need:
                return False
            if inside_distance(x, y) < EDGE_CLEAR:
                return False
        return True

    def simplify(self, cells, layer: int, need: float, field: Field):
        pts = [(i * PITCH, j * PITCH) for _, i, j in cells]
        if len(pts) < 3:
            return pts
        out = [pts[0]]
        start = 0
        while start < len(pts) - 1:
            end = min(len(pts) - 1, start + 140)
            chosen = start + 1
            while end > start + 1:
                if self.segment_ok(pts[start], pts[end], layer, need, field):
                    chosen = end
                    break
                end -= 1
            out.append(pts[chosen])
            start = chosen
        return out

    def emit(self, net: str, path, need: float, field: Field) -> list[tuple[int, float, float, float, float]]:
        """Trasforma il percorso in piste e vie; restituisce i tratti davvero disegnati."""
        runs: list[list[tuple[int, int, int]]] = []
        current: list[tuple[int, int, int]] = []
        last_layer = None
        for node in path:
            layer = node // NXY
            rest = node % NXY
            j, i = divmod(rest, NX)
            if last_layer is not None and layer != last_layer:
                runs.append(current)
                current = []
                self.vias.append((net, i * PITCH, j * PITCH))
            current.append((layer, i, j))
            last_layer = layer
        if current:
            runs.append(current)
        width = track_width(net)
        drawn = []
        for run in runs:
            layer = run[0][0]
            points = self.simplify(run, layer, need, field)
            for a, b in zip(points, points[1:]):
                if a == b:
                    continue
                self.tracks.append((net, layer, a[0], a[1], b[0], b[1], width))
                drawn.append((layer, a[0], a[1], b[0], b[1]))
        return drawn

    # ---- instradamento -----------------------------------------------------

    def route_net(self, net: str, pads) -> bool:
        width = track_width(net)
        need = MIN_CLEARANCE + width / 2.0 + EPS
        field = self.build_field(net)

        # catena per vicinanza, partendo dal pad piu' in alto
        remaining = sorted(pads, key=lambda p: (p.GetPosition().y, p.GetPosition().x))
        chain = [remaining.pop(0)]
        while remaining:
            last = chain[-1].GetPosition()
            nxt = min(remaining, key=lambda p: (p.GetPosition().x - last.x) ** 2 + (p.GetPosition().y - last.y) ** 2)
            remaining.remove(nxt)
            chain.append(nxt)

        def seed(node):
            rest = node % NXY
            return (rest % NX, rest // NX)

        tree = set(self.pad_nodes(chain[0]))
        seeds = {seed(node) for node in tree}
        for pad in chain[1:]:
            h = self.chamfer(seeds)
            path = self.search(field, self.pad_nodes(pad), tree, width, h)
            if path is None:
                print(f"  FALLITO {net}: pad {pad.GetNumber()} a {pcbnew.ToMM(pad.GetPosition().x) - ORIGIN_X:.2f},{pcbnew.ToMM(pad.GetPosition().y) - ORIGIN_Y:.2f}")
                return False
            drawn = self.emit(net, path, need, field)
            for layer, x1, y1, x2, y2 in drawn:
                steps = max(1, int(math.hypot(x2 - x1, y2 - y1) / (PITCH / 2.0)))
                for s in range(steps + 1):
                    x = x1 + (x2 - x1) * s / steps
                    y = y1 + (y2 - y1) * s / steps
                    i = int(round(x / PITCH))
                    j = int(round(y / PITCH))
                    node = layer * NXY + j * NX + i
                    tree.add(node)
                    seeds.add((i, j))
            for pad_node in self.pad_nodes(pad):
                tree.add(pad_node)
                seeds.add(seed(pad_node))
        return True

    def stitch_ground(self, pads) -> tuple[int, int]:
        net = "GND"
        need = CLEARANCE + TRACK_W / 2.0 + EPS
        via_need = MIN_CLEARANCE + VIA_DIAM / 2.0 + EPS
        field = self.build_field(net)
        done = 0
        missing = 0
        for pad in pads:
            if not pad.IsOnLayer(pcbnew.F_Cu) or pad.IsOnLayer(pcbnew.B_Cu):
                continue  # i pad passanti arrivano gia' al piano
            starts = [node for node in self.pad_nodes(pad) if node < NXY]
            start_set = set(starts)

            def goal(node, field=field, start_set=start_set):
                if node in start_set:
                    return False
                i = (node % NXY) % NX
                j = (node % NXY) // NX
                if field.gap[F][node] < via_need or field.gap[B][node] < via_need:
                    return False
                return inside_distance(i * PITCH, j * PITCH) >= EDGE_CLEAR + VIA_DIAM / 2.0

            path = self.search(field, starts, goal, TRACK_W, None, limit=8.0, via=False)
            if path is None:
                print(f"  cucitura GND fallita: pad {pad.GetNumber()} a {pcbnew.ToMM(pad.GetPosition().x) - ORIGIN_X:.2f},{pcbnew.ToMM(pad.GetPosition().y) - ORIGIN_Y:.2f}")
                missing += 1
                continue
            self.emit(net, path, need, field)
            node = path[-1]
            i = (node % NXY) % NX
            j = (node % NXY) // NX
            self.vias.append((net, i * PITCH, j * PITCH))
            field.circle(i * PITCH, j * PITCH, VIA_DIAM / 2.0, F)
            field.circle(i * PITCH, j * PITCH, VIA_DIAM / 2.0, B)
            done += 1
        return done, missing

    # ---- scrittura ---------------------------------------------------------

    def write(self) -> None:
        for net, layer, x1, y1, x2, y2, width in self.tracks:
            track = pcbnew.PCB_TRACK(self.board)
            track.SetNet(self.board.FindNet(net))
            track.SetLayer(pcbnew.F_Cu if layer == F else pcbnew.B_Cu)
            track.SetWidth(pcbnew.FromMM(width))
            track.SetStart(pcbnew.VECTOR2I(pcbnew.FromMM(ORIGIN_X + x1), pcbnew.FromMM(ORIGIN_Y + y1)))
            track.SetEnd(pcbnew.VECTOR2I(pcbnew.FromMM(ORIGIN_X + x2), pcbnew.FromMM(ORIGIN_Y + y2)))
            self.board.Add(track)
        for net, x, y in self.vias:
            via = pcbnew.PCB_VIA(self.board)
            via.SetNet(self.board.FindNet(net))
            via.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(ORIGIN_X + x), pcbnew.FromMM(ORIGIN_Y + y)))
            via.SetWidth(pcbnew.FromMM(VIA_DIAM))
            via.SetDrill(pcbnew.FromMM(VIA_DRILL))
            via.SetViaType(pcbnew.VIATYPE_THROUGH)
            via.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
            self.board.Add(via)


def main() -> None:
    board = pcbnew.LoadBoard(str(BOARD))
    for item in list(board.GetTracks()):
        board.RemoveNative(item)

    probe = Router(board)
    pads = probe.collect_pads()

    signal = {name: group for name, group in pads.items() if name != "GND"}
    power = {name: group for name, group in signal.items() if name in POWER_NETS}
    simple = {name: group for name, group in signal.items() if name not in POWER_NETS and len(group) == 2}
    multi = {name: group for name, group in signal.items() if name not in POWER_NETS and len(group) > 2}

    def span(group):
        xs = [p.GetPosition().x for p in group]
        ys = [p.GetPosition().y for p in group]
        return math.hypot(max(xs) - min(xs), max(ys) - min(ys))

    base = sorted(simple, key=lambda n: (span(simple[n]), n))
    base += sorted(multi, key=lambda n: (span(multi[n]), n))
    base += sorted(power, key=lambda n: (span(power[n]), n))

    def attempt(order):
        router = Router(board)
        _, missing = router.stitch_ground(pads.get("GND", []))
        failed = []
        for net in order:
            if not router.route_net(net, signal[net]):
                failed.append(net)
        return router, failed, missing

    order = base
    best = None
    for index in range(4):
        router, failed, missing = attempt(order)
        print(f"tentativo {index + 1}: {len(failed)} net aperti, {missing} cuciture mancanti", flush=True)
        score = (len(failed) + missing, len(router.vias))
        if best is None or score < best[0]:
            best = (score, router, failed, missing)
        if not failed and not missing:
            break
        order = failed + [net for net in order if net not in failed]

    score, router, failed, missing = best
    print(f"piste {len(router.tracks)}, vie {len(router.vias)}")
    if failed:
        print("NET NON TRACCIATI: " + ", ".join(failed))
    if missing:
        print(f"cuciture GND mancanti: {missing}")

    router.write()
    pcbnew.SaveBoard(str(BOARD), board)

    filler = pcbnew.ZONE_FILLER(board)
    filler.Fill(board.Zones())
    pcbnew.SaveBoard(str(BOARD), board)


if __name__ == "__main__":
    main()
