"""Traccia le piste della scheda PodereBot IO, revisione D.

Carica `poderebot-io.kicad_pcb`, cancella le piste gia' presenti (cosi' lo script si puo'
rilanciare) e ricostruisce tutti i collegamenti, in modo deterministico. Le piste vivono qui
dentro: il PCB e' il risultato, non la fonte.

Il tracciato e' quello che farebbe una persona:

- ogni tratto sta a 0, 45, 90 o 135 gradi;
- la pista parte dal centro del pad ed esce diritta, perpendicolare al bordo, per almeno 0,5 mm
  oltre il pad (i pad tondi ammettono anche l'uscita a 45 gradi, che per un cerchio e' radiale);
- poi gira solo di 45 o 90 gradi alla volta, quindi nessun angolo acuto, e le curve a 90 costano
  piu' di due curve a 45, cosi' gli spigoli escono smussati;
- i net con piu' di due pad vanno da pad a pad (albero minimo), senza giunzioni sulle piste:
  niente Y; sullo stesso pad due piste escono ad almeno 90 gradi l'una dall'altra.

La ricerca e' un A* su una griglia a passo 0,254 mm allineata al pad 1 di J1 (layout.py porta un
pad di ogni footprint sulla stessa griglia). Lo stato e' (strato, nodo, direzione di arrivo), cosi'
il costo delle curve e il divieto delle curve strette sono esatti. I pad rimasti fuori griglia
(il secondo pad di un passivo, per esempio) si raggiungono spostando i vertici vicini lungo le
proprie rette, senza cambiare gli angoli; alla fine ogni pista e ogni via vengono verificate con
la geometria esatta prima di essere accettate.

Regole: due strati, GND resta il piano su B.Cu e non viene tracciato (restano solo le vie di
cucitura dei pad SMD); i segnali stanno su F.Cu, B.Cu serve solo agli incroci e costa di piu'
perche' ogni pista taglia il piano di massa; +5V e +5V_PI si tracciano, perche' su due strati non
c'e' un piano libero da dedicargli (240 mA, 0,5 mm bastano); piste 0,25 mm (0,5 mm per +5V e
+5V_PI); vie 0,6/0,3 mm; spaziatura 0,3 mm, che scende a 0,2 mm solo verso i pad del 2x20 (nei
canali da 0,84 mm fra i pad 0,3 non entra con una pista da 0,25); 0,5 mm dal bordo scheda; nessuna
pista e nessuna via entro 3 mm dal centro dei fori di fissaggio, dove poggiano i distanziali.

Si esegue con la Python che KiCad porta con se', perche' serve il modulo pcbnew:

    "C:\\Users\\matteo\\AppData\\Local\\Programs\\KiCad\\10.0\\bin\\python.exe" route.py
"""

from __future__ import annotations

import heapq
import math
import random
from array import array
from collections import Counter
from pathlib import Path

import pcbnew

HERE = Path(__file__).resolve().parent
BOARD = HERE / "poderebot-io.kicad_pcb"

# coordinate assolute: l'angolo in alto a sinistra della scheda, come in layout.py
ORIGIN_X = 100.0
ORIGIN_Y = 44.0
BOARD_W = 80.0
BOARD_H = 60.0
CORNER_R = 3.0

PITCH_NM = 254_000  # 10 mil: il passo del 2x20 vale dieci nodi
PITCH = PITCH_NM / 1e6
HEADER = "J1"

F = 0
B = 1

TRACK_W = 0.25
POWER_W = 0.5
# le etichette dello schema sono locali: KiCad prefissa i net con il foglio
# GND e' la zona su B.Cu: non si traccia. Il +5V si traccia, non c'e' un piano per lui.
POWER_NETS = {"/+5V_PI", "/+5V"}
GND = "/GND"
PLUS5 = "/+5V"
PLANE_NETS = {GND}
CLEARANCE = 0.3
HEADER_CLEARANCE = 0.25  # solo verso i pad del 2x20: 0,25 chiude il canale fra i due ordini di pad (0,24 mm) e impedisce alle piste di tagliare il piano in strisce
EDGE_CLEAR = 0.5
VIA_DIAM = 0.6
VIA_DRILL = 0.3
STUB = 0.5  # tratto diritto minimo oltre il bordo del pad
# Attorno ai fori di fissaggio poggiano i distanziali metallici, sopra (M-F) e sotto (F-F) la scheda:
# esagono da 5 mm, cioe' 2,89 mm dal centro allo spigolo. Nessuna pista e nessuna via entro 3,0 mm dal
# centro del foro, su nessuno dei due strati: altrimenti fra pista e distanziale resta solo la vernice.
STANDOFF_KEEPOUT = 3.0
EPS = 0.03  # margine contro la discretizzazione della griglia
TOL = 1e-6
MAX_GAP = 1.0  # oltre questa distanza un nodo e' libero per qualsiasi pista

B_CU_COST = 3.0  # ogni pista su B.Cu taglia il piano di massa: preferire F.Cu
HEADER_B_PENALTY = 0.6  # su B.Cu, dentro la fascia del 2x20: vedi Router._header_band
VIA_COST = 4.0
TURN_45 = 1.0
TURN_90 = 2.6  # piu' di due curve a 45: gli spigoli escono smussati
DIAGONAL_COST = 1.1  # le diagonali servono per i raccordi, non per attraversare la scheda
HEURISTIC_WEIGHT = 1.15
DETOUR_LIMIT = 2.5
DETOUR_EXTRA = 30.0

# direzioni in senso orario con y verso il basso: E, SE, S, SO, O, NO, N, NE
DIRS = ((1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1), (1, -1))
UNIT = tuple((dx / math.hypot(dx, dy), dy / math.hypot(dx, dy)) for dx, dy in DIRS)
FREE = 8  # appena dopo una via: qualsiasi direzione
NDIR = 9
TURNS = tuple(
    ((d, 0.0), ((d + 1) % 8, TURN_45), ((d - 1) % 8, TURN_45), ((d + 2) % 8, TURN_90), ((d - 2) % 8, TURN_90))
    for d in range(8)
)


def turn_cost(d: int, nd: int) -> float | None:
    """Costo della curva da d a nd; None se la curva e' piu' stretta di 90 gradi."""
    if d == FREE:
        return 0.0
    delta = (nd - d) % 8
    if delta == 0:
        return 0.0
    if delta in (1, 7):
        return TURN_45
    if delta in (2, 6):
        return TURN_90
    return None


def direction_of(dx: float, dy: float) -> int | None:
    length = math.hypot(dx, dy)
    if length < TOL:
        return None
    for index, (ux, uy) in enumerate(UNIT):
        if abs(dx / length - ux) < 1e-6 and abs(dy / length - uy) < 1e-6:
            return index
    return None


def track_width(net: str) -> float:
    return POWER_W if net in POWER_NETS else TRACK_W


def inside_distance(x: float, y: float) -> float:
    """Distanza dal bordo scheda (positiva dentro), contorno con angoli arrotondati."""
    qx = abs(x - BOARD_W / 2.0) - (BOARD_W / 2.0 - CORNER_R)
    qy = abs(y - BOARD_H / 2.0) - (BOARD_H / 2.0 - CORNER_R)
    outside = math.hypot(max(qx, 0.0), max(qy, 0.0))
    signed = outside + min(max(qx, qy), 0.0) - CORNER_R
    return -signed


# ---- geometria esatta -------------------------------------------------------


def point_segment(px, py, ax, ay, bx, by) -> float:
    dx, dy = bx - ax, by - ay
    length2 = dx * dx + dy * dy
    if length2 <= 0.0:
        return math.hypot(px - ax, py - ay)
    t = ((px - ax) * dx + (py - ay) * dy) / length2
    t = 0.0 if t < 0.0 else 1.0 if t > 1.0 else t
    return math.hypot(px - ax - t * dx, py - ay - t * dy)


def segments_cross(ax, ay, bx, by, cx, cy, dx, dy) -> bool:
    def orient(px, py, qx, qy, rx, ry):
        v = (qx - px) * (ry - py) - (qy - py) * (rx - px)
        return 0 if abs(v) < 1e-12 else (1 if v > 0 else -1)

    o1 = orient(ax, ay, bx, by, cx, cy)
    o2 = orient(ax, ay, bx, by, dx, dy)
    o3 = orient(cx, cy, dx, dy, ax, ay)
    o4 = orient(cx, cy, dx, dy, bx, by)
    return o1 != o2 and o3 != o4 and o1 != 0 and o2 != 0 and o3 != 0 and o4 != 0


def segment_segment(ax, ay, bx, by, cx, cy, dx, dy) -> float:
    if segments_cross(ax, ay, bx, by, cx, cy, dx, dy):
        return 0.0
    return min(
        point_segment(ax, ay, cx, cy, dx, dy),
        point_segment(bx, by, cx, cy, dx, dy),
        point_segment(cx, cy, ax, ay, bx, by),
        point_segment(dx, dy, ax, ay, bx, by),
    )


class Pad:
    """Un pad letto dal board, in coordinate relative alla scheda."""

    def __init__(self, index: int, pad) -> None:
        self.index = index
        self.net = pad.GetNetname()
        self.ref = pad.GetParentFootprint().GetReference()
        self.number = pad.GetNumber()
        self.header = self.ref == HEADER
        pos = pad.GetPosition()
        self.x = pcbnew.ToMM(pos.x) - ORIGIN_X
        self.y = pcbnew.ToMM(pos.y) - ORIGIN_Y
        # KiCad 10 vuole lo strato: senza, GetSize e GetShape aprono un dialogo modale e bloccano
        layer = pcbnew.F_Cu if pad.IsOnLayer(pcbnew.F_Cu) else pcbnew.B_Cu
        size = pad.GetSize(layer)
        sx, sy = pcbnew.ToMM(size.x), pcbnew.ToMM(size.y)
        self.circle = pad.GetShape(layer) == pcbnew.PAD_SHAPE_CIRCLE
        angle = math.radians(pad.GetOrientation().AsDegrees())
        self.ca, self.sa = math.cos(angle), math.sin(angle)
        self.r = sx / 2.0
        self.hx, self.hy = sx / 2.0, sy / 2.0
        layers = []
        if pad.IsOnLayer(pcbnew.F_Cu):
            layers.append(F)
        if pad.IsOnLayer(pcbnew.B_Cu):
            layers.append(B)
        self.copper = tuple(layers)
        # un foro non metallizzato non ha rame, ma le piste devono starne lontane
        self.layers = self.copper or (F, B)
        self.reach = self.r if self.circle else math.hypot(self.hx, self.hy)

    def name(self) -> str:
        return f"{self.ref}.{self.number}"

    def distance(self, px: float, py: float) -> float:
        if self.circle:
            return math.hypot(px - self.x, py - self.y) - self.r
        dx, dy = px - self.x, py - self.y
        lx = dx * self.ca + dy * self.sa
        ly = -dx * self.sa + dy * self.ca
        return math.hypot(max(abs(lx) - self.hx, 0.0), max(abs(ly) - self.hy, 0.0))

    def segment_distance(self, ax, ay, bx, by) -> float:
        if self.circle:
            return point_segment(self.x, self.y, ax, ay, bx, by) - self.r
        # nel riferimento del pad il rettangolo e' allineato agli assi
        def local(px, py):
            dx, dy = px - self.x, py - self.y
            return dx * self.ca + dy * self.sa, -dx * self.sa + dy * self.ca

        lax, lay = local(ax, ay)
        lbx, lby = local(bx, by)
        if clip_box(lax, lay, lbx, lby, self.hx, self.hy):
            return 0.0
        hx, hy = self.hx, self.hy
        corners = ((-hx, -hy), (hx, -hy), (hx, hy), (-hx, hy))
        best = float("inf")
        for k in range(4):
            cx, cy = corners[k]
            dx, dy = corners[(k + 1) % 4]
            best = min(best, segment_segment(lax, lay, lbx, lby, cx, cy, dx, dy))
        return best

    def exit_dirs(self) -> tuple[int, ...]:
        """Direzioni perpendicolari al bordo: tutte e otto per un cerchio, quattro per un rettangolo."""
        if self.circle:
            return tuple(range(8))
        out = []
        for d, (ux, uy) in enumerate(UNIT):
            along = abs(ux * self.ca + uy * self.sa)
            across = abs(-ux * self.sa + uy * self.ca)
            if abs(along - 1.0) < 1e-6 or abs(across - 1.0) < 1e-6:
                out.append(d)
        return tuple(out)

    def extent(self, d: int) -> float:
        """Distanza dal centro al bordo lungo la direzione d."""
        if self.circle:
            return self.r
        ux, uy = UNIT[d]
        along = abs(ux * self.ca + uy * self.sa)
        across = abs(-ux * self.sa + uy * self.ca)
        limits = []
        if along > 1e-9:
            limits.append(self.hx / along)
        if across > 1e-9:
            limits.append(self.hy / across)
        return min(limits)


def clip_box(ax, ay, bx, by, hx, hy) -> bool:
    """True se il segmento tocca il rettangolo [-hx,hx]x[-hy,hy] (Liang-Barsky)."""
    t0, t1 = 0.0, 1.0
    dx, dy = bx - ax, by - ay
    for p, q in ((-dx, ax + hx), (dx, hx - ax), (-dy, ay + hy), (dy, hy - ay)):
        if abs(p) < 1e-15:
            if q < 0:
                return False
            continue
        t = q / p
        if p < 0:
            if t > t1:
                return False
            t0 = max(t0, t)
        else:
            if t < t0:
                return False
            t1 = min(t1, t)
    return t0 <= t1


# ---- griglia e campo delle distanze -----------------------------------------


class Grid:
    def __init__(self, ox_nm: int, oy_nm: int) -> None:
        self.ox_nm = ox_nm
        self.oy_nm = oy_nm
        self.ox = ox_nm / 1e6
        self.oy = oy_nm / 1e6
        self.nx = int((BOARD_W - self.ox) / PITCH) + 1
        self.ny = int((BOARD_H - self.oy) / PITCH) + 1
        self.nxy = self.nx * self.ny

    def x(self, i: int) -> float:
        return (self.ox_nm + i * PITCH_NM) / 1e6

    def y(self, j: int) -> float:
        return (self.oy_nm + j * PITCH_NM) / 1e6

    def nearest(self, x: float, y: float) -> tuple[int, int]:
        return int(round((x - self.ox) / PITCH)), int(round((y - self.oy) / PITCH))

    def on_grid(self, x: float, y: float) -> bool:
        i, j = self.nearest(x, y)
        return abs(self.x(i) - x) < TOL and abs(self.y(j) - y) < TOL


class Field:
    """Per ogni nodo e strato, distanza dal rame piu' vicino (o dal bordo, meno la differenza fra
    le due spaziature). Le piste gia' posate ci finiscono dentro man mano."""

    def __init__(self, grid: Grid) -> None:
        self.grid = grid
        base = array("f", [0.0]) * grid.nxy
        shift = EDGE_CLEAR - CLEARANCE
        for j in range(grid.ny):
            y = grid.y(j)
            row = j * grid.nx
            for i in range(grid.nx):
                base[row + i] = min(MAX_GAP, inside_distance(grid.x(i), y) - shift)
        self.gap = [array("f", base), array("f", base)]

    def copy(self) -> Field:
        other = Field.__new__(Field)
        other.grid = self.grid
        other.gap = [array("f", self.gap[F]), array("f", self.gap[B])]
        return other

    def _box(self, x0, y0, x1, y1):
        g = self.grid
        i0 = max(0, int((x0 - g.ox) / PITCH))
        i1 = min(g.nx - 1, int((x1 - g.ox) / PITCH) + 1)
        j0 = max(0, int((y0 - g.oy) / PITCH))
        j1 = min(g.ny - 1, int((y1 - g.oy) / PITCH) + 1)
        return i0, i1, j0, j1

    def pad(self, pad: Pad, shrink: float = 0.0) -> None:
        reach = pad.reach + MAX_GAP
        i0, i1, j0, j1 = self._box(pad.x - reach, pad.y - reach, pad.x + reach, pad.y + reach)
        g = self.grid
        for layer in pad.layers:
            gap = self.gap[layer]
            for j in range(j0, j1 + 1):
                y = g.y(j)
                row = j * g.nx
                for i in range(i0, i1 + 1):
                    d = pad.distance(g.x(i), y) + shrink
                    if d < 0.0:
                        d = 0.0
                    if d < gap[row + i]:
                        gap[row + i] = d

    def circle(self, layer: int, cx: float, cy: float, radius: float) -> None:
        reach = radius + MAX_GAP
        i0, i1, j0, j1 = self._box(cx - reach, cy - reach, cx + reach, cy + reach)
        g = self.grid
        gap = self.gap[layer]
        for j in range(j0, j1 + 1):
            dy = g.y(j) - cy
            row = j * g.nx
            for i in range(i0, i1 + 1):
                d = math.hypot(g.x(i) - cx, dy) - radius
                if d < 0.0:
                    d = 0.0
                if d < gap[row + i]:
                    gap[row + i] = d

    def segment(self, layer: int, x1, y1, x2, y2, half: float) -> None:
        g = self.grid
        gap = self.gap[layer]
        reach = half + MAX_GAP
        dx, dy = x2 - x1, y2 - y1
        length = math.hypot(dx, dy)
        length2 = length * length
        i0, i1, j0, j1 = self._box(min(x1, x2) - reach, min(y1, y2) - reach, max(x1, x2) + reach, max(y1, y2) + reach)
        for j in range(j0, j1 + 1):
            y = g.y(j)
            row = j * g.nx
            a, b = i0, i1
            if abs(dy) > 1e-9 and length > 0.0:
                # la capsula taglia la riga in un intervallo: inutile guardare fuori
                xc = x1 + (y - y1) * dx / dy
                w = reach * length / abs(dy)
                a = max(i0, int((xc - w - g.ox) / PITCH))
                b = min(i1, int((xc + w - g.ox) / PITCH) + 1)
            py = y - y1
            for i in range(a, b + 1):
                px = g.x(i) - x1
                if length2 > 0.0:
                    t = (px * dx + py * dy) / length2
                    t = 0.0 if t < 0.0 else 1.0 if t > 1.0 else t
                    d = math.hypot(px - t * dx, py - t * dy) - half
                else:
                    d = math.hypot(px, py) - half
                if d < 0.0:
                    d = 0.0
                if d < gap[row + i]:
                    gap[row + i] = d


# ---- instradamento -----------------------------------------------------------


class Route:
    """Una connessione tracciata: vertici, strato di ogni tratto, vie nei vertici dove cambia."""

    def __init__(self, net: str, points: list[tuple[float, float]], layers: list[int]) -> None:
        self.net = net
        self.points = points
        self.layers = layers

    def vias(self) -> list[tuple[float, float]]:
        return [self.points[m] for m in range(1, len(self.points) - 1) if self.layers[m - 1] != self.layers[m]]

    def segments(self):
        for m, layer in enumerate(self.layers):
            (x1, y1), (x2, y2) = self.points[m], self.points[m + 1]
            yield layer, x1, y1, x2, y2


class Router:
    def __init__(self, board, grid: Grid, pads: list[Pad], field: Field) -> None:
        self.board = board
        self.grid = grid
        self.pads = pads
        self.field = field
        self.tracks: list[tuple[str, int, float, float, float, float, float]] = []
        self.vias: list[tuple[str, float, float]] = []
        self.used: dict[int, set[int]] = {}
        self.no_via = self._header_zone()
        self.header_band = self._header_band()

    def _header_zone(self) -> bytearray:
        """Niente vie fra i pad del 2x20: li' passano solo le piste."""
        g = self.grid
        zone = bytearray(g.nxy)
        header = [p for p in self.pads if p.header]
        if not header:
            return zone
        x0 = min(p.x for p in header) - 2.2
        x1 = max(p.x for p in header) + 2.2
        y0 = min(p.y for p in header) - 2.2
        y1 = max(p.y for p in header) + 1.7
        for j in range(g.ny):
            y = g.y(j)
            if not y0 <= y <= y1:
                continue
            for i in range(g.nx):
                if x0 <= g.x(i) <= x1:
                    zone[j * g.nx + i] = 1
        return zone

    def _header_band(self) -> bytearray:
        """Fascia attorno ai due ordini di pad del 2x20.

        Su B.Cu una pista orizzontale qui taglia il piano di massa in strisce isolate: fra i pad
        di uno stesso ordine restano 0,24 mm di rame, e una pista che corre fra i due ordini
        chiude la tasca attorno a un pad di massa. La fascia non e' vietata, ma costa: il router
        la usa solo se non c'e' alternativa.
        """
        g = self.grid
        band = bytearray(g.nxy)
        header = [p for p in self.pads if p.header]
        if not header:
            return band
        x0 = min(p.x for p in header) - 2.0
        x1 = max(p.x for p in header) + 2.0
        y0 = min(p.y for p in header) - 2.5
        y1 = max(p.y for p in header) + 2.5
        for j in range(g.ny):
            y = g.y(j)
            if not y0 <= y <= y1:
                continue
            for i in range(g.nx):
                if x0 <= g.x(i) <= x1:
                    band[j * g.nx + i] = 1
        return band

    # ---- verifica esatta ---------------------------------------------------
    @staticmethod
    def clip_attached(ax, ay, bx, by, ends):
        """Toglie da una pista dello stesso net il tratto vicino al centro di un pad terminale:
        li' le piste si toccano per forza, e le uscite distano gia' almeno 90 gradi."""
        for pad in ends:
            radius = pad.reach + 0.35
            for (px, py), (qx, qy) in (((ax, ay), (bx, by)), ((bx, by), (ax, ay))):
                if abs(px - pad.x) < TOL and abs(py - pad.y) < TOL:
                    length = math.hypot(qx - px, qy - py)
                    if length <= radius:
                        return None
                    ax, ay = px + (qx - px) * radius / length, py + (qy - py) * radius / length
                    bx, by = qx, qy
                    break
        return ax, ay, bx, by

    def segment_clear(self, net, layer, x1, y1, x2, y2, half, ends=()) -> bool:
        """Spaziature esatte di un tratto. ends: pad terminali del tratto, che vengono ignorati
        insieme alla parte delle piste dello stesso net che parte dal loro centro."""
        if inside_distance(x1, y1) < EDGE_CLEAR + half - TOL or inside_distance(x2, y2) < EDGE_CLEAR + half - TOL:
            return False
        skip = {pad.index for pad in ends}
        lo_x, hi_x = min(x1, x2) - half - 3.0, max(x1, x2) + half + 3.0
        lo_y, hi_y = min(y1, y2) - half - 3.0, max(y1, y2) + half + 3.0
        for pad in self.pads:
            if pad.index in skip or layer not in pad.layers:
                continue
            if pad.x < lo_x - pad.reach or pad.x > hi_x + pad.reach or pad.y < lo_y - pad.reach or pad.y > hi_y + pad.reach:
                continue
            need = HEADER_CLEARANCE if pad.header else CLEARANCE
            if pad.segment_distance(x1, y1, x2, y2) - half < need - TOL:
                return False
        for tnet, tlayer, ax, ay, bx, by, width in self.tracks:
            if tlayer != layer:
                continue
            if max(ax, bx) < lo_x - width or min(ax, bx) > hi_x + width or max(ay, by) < lo_y - width or min(ay, by) > hi_y + width:
                continue
            if tnet == net and ends:
                clipped = self.clip_attached(ax, ay, bx, by, ends)
                if clipped is None:
                    continue
                ax, ay, bx, by = clipped
            if segment_segment(x1, y1, x2, y2, ax, ay, bx, by) - half - width / 2.0 < CLEARANCE - TOL:
                return False
        for vnet, vx, vy in self.vias:
            if point_segment(vx, vy, x1, y1, x2, y2) - half - VIA_DIAM / 2.0 < CLEARANCE - TOL:
                return False
        return True

    def via_clear(self, net, x, y) -> bool:
        radius = VIA_DIAM / 2.0
        if inside_distance(x, y) < EDGE_CLEAR + radius - TOL:
            return False
        for pad in self.pads:
            if abs(pad.x - x) > pad.reach + 2.0 or abs(pad.y - y) > pad.reach + 2.0:
                continue
            need = HEADER_CLEARANCE if pad.header else CLEARANCE
            if pad.distance(x, y) - radius < need - TOL:
                return False
        for tnet, tlayer, ax, ay, bx, by, width in self.tracks:
            if tnet == net:
                continue
            if point_segment(x, y, ax, ay, bx, by) - radius - width / 2.0 < CLEARANCE - TOL:
                return False
        for vnet, vx, vy in self.vias:
            if math.hypot(vx - x, vy - y) - VIA_DIAM < CLEARANCE - TOL:
                return False
        return True

    def route_clear(self, route: Route, start: Pad, end: Pad) -> bool:
        half = track_width(route.net) / 2.0
        last = len(route.layers) - 1
        for m, (layer, x1, y1, x2, y2) in enumerate(route.segments()):
            ends = []
            if m == 0:
                ends.append(start)
            if m == last:
                ends.append(end)
            if not self.segment_clear(route.net, layer, x1, y1, x2, y2, half, ends):
                return False
        for x, y in route.vias():
            if not self.via_clear(route.net, x, y):
                return False
        return True

    # ---- uscite dai pad --------------------------------------------------------

    def free_dirs(self, pad: Pad) -> list[int]:
        used = self.used.get(pad.index, set())
        blocked = set()
        for d in used:
            blocked.update((d, (d + 1) % 8, (d - 1) % 8))
        return [d for d in pad.exit_dirs() if d not in blocked]

    def stub_options(self, pad: Pad, net: str, margin: float):
        """Uscite possibili da un pad: (strato, direzione, nodo finale, lunghezza)."""
        g = self.grid
        width = track_width(net)
        need = CLEARANCE + width / 2.0 + EPS + margin
        si, sj = g.nearest(pad.x, pad.y)
        # il centro del pad puo' stare fuori griglia: le lunghezze si misurano dal centro vero
        ox, oy = g.x(si) - pad.x, g.y(sj) - pad.y
        options = []
        for d in self.free_dirs(pad):
            di, dj = DIRS[d]
            ux, uy = UNIT[d]
            step = PITCH * math.hypot(di, dj)
            # il nodo finale deve stare oltre il pad di almeno STUB e lontano dal pad quanto serve
            reach = pad.extent(d) + max(STUB, need) + 0.13 - (ox * ux + oy * uy)
            k = max(1, math.ceil((reach - 1e-9) / step))
            ti, tj = si + di * k, sj + dj * k
            if not (0 <= ti < g.nx and 0 <= tj < g.ny):
                continue
            tx, ty = g.x(ti), g.y(tj)
            for layer in pad.copper:
                if self.field.gap[layer][tj * g.nx + ti] < need:
                    continue
                if not self.segment_clear(net, layer, pad.x, pad.y, tx, ty, width / 2.0, (pad,)):
                    continue
                options.append((layer, d, tj * g.nx + ti, k * step))
        return options

    # ---- A* ----------------------------------------------------------------------

    def search(self, net: str, start: Pad, end: Pad, margin: float):
        g = self.grid
        nx, nxy = g.nx, g.nxy
        width = track_width(net)
        need = CLEARANCE + width / 2.0 + EPS + margin
        via_need = CLEARANCE + VIA_DIAM / 2.0 + EPS + margin
        starts = self.stub_options(start, net, margin)
        goals_list = self.stub_options(end, net, margin)
        if not starts or not goals_list:
            return None
        goals: dict[int, list] = {}
        for layer, d, cell, length in goals_list:
            goals.setdefault(layer * nxy + cell, []).append(((d + 4) % 8, length, layer, d))
        ti, tj = g.nearest(end.x, end.y)
        slack = max(length for _, _, _, length in goals_list)
        sq2m2 = math.sqrt(2.0) - 2.0

        def h(cell):
            j, i = divmod(cell, nx)
            dx = abs(i - ti)
            dy = abs(j - tj)
            v = (dx + dy + sq2m2 * (dx if dx < dy else dy)) * PITCH - slack
            return v * HEURISTIC_WEIGHT if v > 0.0 else 0.0

        offsets = tuple(di + dj * nx for di, dj in DIRS)
        flat = tuple(PITCH * math.hypot(di, dj) * (DIAGONAL_COST if di and dj else 1.0) for di, dj in DIRS)
        step_cost = (flat, tuple(c * B_CU_COST for c in flat))
        # un giro troppo lungo e' peggio di un componente spostato: oltre questo costo si rinuncia
        limit = DETOUR_LIMIT * octile(start, end) + DETOUR_EXTRA
        free_moves = tuple((d, 0.0) for d in range(8))
        total = 2 * nxy * NDIR
        inf = float("inf")
        gscore = array("d", [inf]) * total
        prev = array("i", [-1]) * total
        heap: list[tuple[float, int, int, float]] = []
        counter = 0
        start_tag = {}
        for layer, d, cell, length in starts:
            state = (layer * nxy + cell) * NDIR + d
            if length < gscore[state]:
                gscore[state] = length
                start_tag[state] = (layer, d)
                heapq.heappush(heap, (length + h(cell), counter, state, length))
                counter += 1
        finals: list[tuple[int, tuple[int, int]]] = []
        gap_f, gap_b = self.field.gap
        no_via = self.no_via
        while heap:
            _, _, state, cost = heapq.heappop(heap)
            if state >= total:
                last, goal = finals[state - total]
                path = [last]
                while prev[last] != -1:
                    last = prev[last]
                    path.append(last)
                path.reverse()
                return path, start_tag[path[0]], goal
            if cost > gscore[state] or cost > limit:
                continue
            d = state % NDIR
            rest = state // NDIR
            layer = 1 if rest >= nxy else 0
            cell = rest - layer * nxy
            options = goals.get(rest)
            if options:
                for e_in, length, glayer, gdir in options:
                    tc = turn_cost(d, e_in)
                    if tc is None:
                        continue
                    final = cost + tc + length
                    finals.append((state, (glayer, gdir)))
                    heapq.heappush(heap, (final, counter, total + len(finals) - 1, final))
                    counter += 1
            gap = gap_b if layer else gap_f
            costs = step_cost[layer]
            base = layer * nxy
            band = self.header_band if layer == B else None
            for nd, tc in (free_moves if d == FREE else TURNS[d]):
                ncell = cell + offsets[nd]
                if gap[ncell] < need:
                    continue
                ng = cost + costs[nd] + tc
                if band is not None and band[ncell]:
                    ng += HEADER_B_PENALTY
                nstate = (base + ncell) * NDIR + nd
                if ng < gscore[nstate]:
                    gscore[nstate] = ng
                    prev[nstate] = state
                    heapq.heappush(heap, (ng + h(ncell), counter, nstate, ng))
                    counter += 1
            if d != FREE and not no_via[cell] and gap_f[cell] >= via_need and gap_b[cell] >= via_need:
                other = 0 if layer else 1
                nstate = (other * nxy + cell) * NDIR + FREE
                ng = cost + VIA_COST
                if ng < gscore[nstate]:
                    gscore[nstate] = ng
                    prev[nstate] = state
                    heapq.heappush(heap, (ng + h(cell), counter, nstate, ng))
                    counter += 1
        return None

    # ---- dalla griglia ai vertici -------------------------------------------------

    def build(self, net: str, start: Pad, end: Pad, path, start_opt, end_opt) -> Route | None:
        g = self.grid
        nxy = g.nxy
        si, sj = g.nearest(start.x, start.y)
        ei, ej = g.nearest(end.x, end.y)
        layer = start_opt[0]
        points = [(g.x(si), g.y(sj))]
        layers: list[int] = []
        for state in path:
            rest = state // NDIR
            slayer = 1 if rest >= nxy else 0
            j, i = divmod(rest - slayer * nxy, g.nx)
            xy = (g.x(i), g.y(j))
            if slayer != layer:
                layer = slayer
                continue
            if xy != points[-1]:
                points.append(xy)
                layers.append(layer)
        points.append((g.x(ei), g.y(ej)))
        layers.append(layer)
        points, layers = merge(points, layers)
        points = correct(points, layers, (start.x, start.y), (end.x, end.y))
        if points is None:
            return None
        route = Route(net, points, layers)
        if not self.stubs_ok(route, start, end):
            return None
        return route

    def stubs_ok(self, route: Route, start: Pad, end: Pad) -> bool:
        for pad, (px, py), (qx, qy) in (
            (start, route.points[0], route.points[1]),
            (end, route.points[-1], route.points[-2]),
        ):
            d = direction_of(qx - px, qy - py)
            if d is None or d not in self.free_dirs(pad):
                return False
            if math.hypot(qx - px, qy - py) < pad.extent(d) + STUB - TOL:
                return False
        return True

    def direct(self, net: str, start: Pad, end: Pad) -> Route | None:
        """Due pad allineati su una direzione ammessa: un tratto solo."""
        d = direction_of(end.x - start.x, end.y - start.y)
        if d is None or d not in self.free_dirs(start) or (d + 4) % 8 not in self.free_dirs(end):
            return None
        length = math.hypot(end.x - start.x, end.y - start.y)
        if length < start.extent(d) + end.extent((d + 4) % 8) + STUB:
            return None
        half = track_width(net) / 2.0
        for layer in (F, B):
            if layer not in start.copper or layer not in end.copper:
                continue
            if self.segment_clear(net, layer, start.x, start.y, end.x, end.y, half, (start, end)):
                return Route(net, [(start.x, start.y), (end.x, end.y)], [layer])
        return None

    def connect(self, net: str, start: Pad, end: Pad) -> Route | None:
        route = self.direct(net, start, end)
        if route is not None:
            return route
        for margin in (0.0, 0.15):
            found = self.search(net, start, end, margin)
            if found is None:
                continue
            path, start_opt, end_opt = found
            route = self.build(net, start, end, path, start_opt, end_opt)
            if route is not None and self.route_clear(route, start, end):
                return route
        return None

    def commit(self, route: Route, start: Pad | None, end: Pad | None) -> None:
        width = track_width(route.net)
        for layer, x1, y1, x2, y2 in route.segments():
            self.tracks.append((route.net, layer, x1, y1, x2, y2, width))
            self.field.segment(layer, x1, y1, x2, y2, width / 2.0)
        for x, y in route.vias():
            self.add_via(route.net, x, y)
        if start is not None:
            (px, py), (qx, qy) = route.points[0], route.points[1]
            self.used.setdefault(start.index, set()).add(direction_of(qx - px, qy - py))
        if end is not None:
            (px, py), (qx, qy) = route.points[-1], route.points[-2]
            self.used.setdefault(end.index, set()).add(direction_of(qx - px, qy - py))

    def add_via(self, net: str, x: float, y: float) -> None:
        self.vias.append((net, x, y))
        self.field.circle(F, x, y, VIA_DIAM / 2.0)
        self.field.circle(B, x, y, VIA_DIAM / 2.0)

    # ---- cucitura dei pad SMD di massa ----------------------------------------------

    def stitch(self, pad: Pad, net: str) -> bool:
        """Un pad SMD di un net di piano scende al piano con un tratto diritto e una via; se lungo
        una delle sue uscite c'e' gia' una via dello stesso net a distanza giusta, usa quella.
        Vale per i pad sul lato superiore e per quelli sul lato inferiore (le resistenze)."""
        half = TRACK_W / 2.0
        layer = F if F in pad.copper else B
        best = None
        for d in pad.exit_dirs():
            ux, uy = UNIT[d]
            low = pad.extent(d) + STUB
            for _, vx, vy in [v for v in self.vias if v[0] == net]:
                along = (vx - pad.x) * ux + (vy - pad.y) * uy
                across = abs(-(vx - pad.x) * uy + (vy - pad.y) * ux)
                if across > TOL or along < max(low, pad.extent(d) + 0.3 + VIA_DIAM / 2.0) - TOL or along > 3.0:
                    continue
                if self.segment_clear(net, layer, pad.x, pad.y, vx, vy, half, (pad,)):
                    if best is None or (0, along) < best[0]:
                        best = ((0, along), d, vx, vy, False)
            start = max(low, pad.extent(d) + 0.3 + VIA_DIAM / 2.0)
            for k in range(16):
                length = start + k * PITCH / 2.0
                vx, vy = pad.x + ux * length, pad.y + uy * length
                if not self.via_clear(net, vx, vy):
                    continue
                if not self.segment_clear(net, F, pad.x, pad.y, vx, vy, half, (pad,)):
                    continue
                if best is None or (1, length) < best[0]:
                    best = ((1, length), d, vx, vy, True)
                break
        if best is None:
            return False
        _, d, vx, vy, new = best
        self.tracks.append((net, layer, pad.x, pad.y, vx, vy, TRACK_W))
        self.field.segment(layer, pad.x, pad.y, vx, vy, TRACK_W / 2.0)
        if new:
            self.add_via(net, vx, vy)
        self.used.setdefault(pad.index, set()).add(d)
        return True

    # ---- scrittura ---------------------------------------------------------------

    def write(self) -> None:
        def point(x, y):
            return pcbnew.VECTOR2I(int(round((ORIGIN_X + x) * 1e6)), int(round((ORIGIN_Y + y) * 1e6)))

        for net, layer, x1, y1, x2, y2, width in self.tracks:
            track = pcbnew.PCB_TRACK(self.board)
            track.SetNet(self.board.FindNet(net))
            track.SetLayer(pcbnew.F_Cu if layer == F else pcbnew.B_Cu)
            track.SetWidth(pcbnew.FromMM(width))
            track.SetStart(point(x1, y1))
            track.SetEnd(point(x2, y2))
            self.board.Add(track)
        for net, x, y in self.vias:
            via = pcbnew.PCB_VIA(self.board)
            via.SetNet(self.board.FindNet(net))
            via.SetPosition(point(x, y))
            via.SetWidth(pcbnew.FromMM(VIA_DIAM))
            via.SetDrill(pcbnew.FromMM(VIA_DRILL))
            via.SetViaType(pcbnew.VIATYPE_THROUGH)
            via.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
            self.board.Add(via)


def merge(points, layers):
    """Toglie i vertici dove la direzione non cambia (le vie restano)."""
    out_p = [points[0]]
    out_l: list[int] = []
    for m in range(1, len(points)):
        layer = layers[m - 1]
        if out_l and out_l[-1] == layer and m < len(points):
            (ax, ay), (bx, by) = out_p[-2], out_p[-1]
            cx, cy = points[m]
            if direction_of(bx - ax, by - ay) == direction_of(cx - bx, cy - by):
                out_p[-1] = (cx, cy)
                continue
        out_p.append(points[m])
        out_l.append(layer)
    return out_p, out_l


def intersect(p, u, q, v):
    """Intersezione delle rette p + s*u e q + t*v."""
    det = u[0] * (-v[1]) - u[1] * (-v[0])
    if abs(det) < 1e-12:
        return None
    rx, ry = q[0] - p[0], q[1] - p[1]
    s = (rx * (-v[1]) - ry * (-v[0])) / det
    return (p[0] + s * u[0], p[1] + s * u[1])


def correct_start(points, exact):
    """Porta il primo vertice sul centro esatto del pad spostando i vertici vicini lungo le loro
    rette: gli angoli restano quelli della griglia."""
    p0 = points[0]
    if abs(p0[0] - exact[0]) < TOL and abs(p0[1] - exact[1]) < TOL:
        return points
    pts = list(points)
    u = UNIT[direction_of(pts[1][0] - pts[0][0], pts[1][1] - pts[0][1])]
    ox, oy = exact[0] - p0[0], exact[1] - p0[1]
    along = ox * u[0] + oy * u[1]
    lx, ly = ox - along * u[0], oy - along * u[1]
    pts[0] = exact
    if abs(lx) < TOL and abs(ly) < TOL:
        return pts
    for k in range(1, len(pts) - 1):
        v_dir = direction_of(pts[k + 1][0] - pts[k][0], pts[k + 1][1] - pts[k][1])
        v = UNIT[v_dir]
        if abs(v[0] * u[1] - v[1] * u[0]) > 1e-9:
            hit = intersect(exact, u, pts[k + 1], v)
            if hit is None:
                return None
            pts[k] = hit
            return pts
        pts[k] = (pts[k][0] + lx, pts[k][1] + ly)
    pts[-1] = (pts[-1][0] + lx, pts[-1][1] + ly)
    return pts


def correct(points, layers, start, end):
    original = [direction_of(b[0] - a[0], b[1] - a[1]) for a, b in zip(points, points[1:])]
    pts = correct_start(points, start)
    if pts is None:
        return None
    pts = correct_start(pts[::-1], end)
    if pts is None:
        return None
    pts = pts[::-1]
    if abs(pts[0][0] - start[0]) > TOL or abs(pts[0][1] - start[1]) > TOL:
        return None
    if abs(pts[-1][0] - end[0]) > TOL or abs(pts[-1][1] - end[1]) > TOL:
        return None
    for (a, b), d in zip(zip(pts, pts[1:]), original):
        if math.hypot(b[0] - a[0], b[1] - a[1]) < 0.1 or direction_of(b[0] - a[0], b[1] - a[1]) != d:
            return None
    return pts


def octile(a: Pad, b: Pad) -> float:
    dx, dy = abs(a.x - b.x), abs(a.y - b.y)
    return max(dx, dy) + (math.sqrt(2.0) - 1.0) * min(dx, dy)


def candidate_pairs(pads: list[Pad]) -> list[tuple[Pad, Pad]]:
    """Tutte le coppie di pad del net, dalla piu' corta: Kruskal le prende finche' il net non e'
    connesso, e se una non passa prova la successiva."""
    pairs = [(a, b) for i, a in enumerate(pads) for b in pads[i + 1 :]]
    return sorted(pairs, key=lambda e: (octile(*e), e[0].index, e[1].index))


def main() -> None:
    board = pcbnew.LoadBoard(str(BOARD))
    for item in list(board.GetTracks()):
        board.RemoveNative(item)

    # l'ordine dei pad deve venire dallo schema, non dall'ordine interno del file: gli indici
    # entrano nelle scelte di parita' del router e senza un ordine stabile due esecuzioni sulla
    # stessa scheda darebbero tracciati diversi.
    ordered = sorted(
        ((fp.GetReference(), pad) for fp in board.GetFootprints() for pad in fp.Pads()),
        key=lambda item: (item[0], item[1].GetNumber()),
    )
    pads = [Pad(index, pad) for index, (_, pad) in enumerate(ordered)]
    header_pad = next(p for fp in board.GetFootprints() if fp.GetReference() == HEADER for p in fp.Pads() if p.GetNumber() == "1")
    hp = header_pad.GetPosition()
    grid = Grid(
        (hp.x - pcbnew.FromMM(ORIGIN_X)) % PITCH_NM,
        (hp.y - pcbnew.FromMM(ORIGIN_Y)) % PITCH_NM,
    )
    base = Field(grid)
    for pad in pads:
        # verso i pad del 2x20 basta 0,2 mm: il campo li vede piu' piccoli di 0,1
        base.pad(pad, CLEARANCE - HEADER_CLEARANCE if pad.header else 0.0)
    # zona vietata dei distanziali: il campo misura la distanza dal rame e il router chiede almeno
    # CLEARANCE, quindi un cerchio di raggio STANDOFF_KEEPOUT - CLEARANCE tiene il bordo di ogni pista
    # e di ogni via a STANDOFF_KEEPOUT dal centro
    for fp in board.GetFootprints():
        if not fp.GetReference().startswith("MH"):
            continue
        pos = fp.GetPosition()
        for layer in (F, B):
            base.circle(layer, pcbnew.ToMM(pos.x) - ORIGIN_X, pcbnew.ToMM(pos.y) - ORIGIN_Y, STANDOFF_KEEPOUT - CLEARANCE)

    nets: dict[str, list[Pad]] = {}
    for pad in pads:
        if pad.net:
            nets.setdefault(pad.net, []).append(pad)

    signal = []
    power = []
    for net in sorted(nets):
        if net in PLANE_NETS or len(nets[net]) < 2:
            continue
        for a, b in candidate_pairs(nets[net]):
            (power if net in POWER_NETS else signal).append((net, a, b))
    # Prima i net corti: trovano posto facilmente e lasciano ordine. L'ordine cambia a ogni
    # tentativo (vedi il ciclo qui sotto).
    signal.sort(key=lambda c: (octile(c[1], c[2]), c[0]))
    power.sort(key=lambda c: (octile(c[1], c[2]), c[0]))
    # L'alimentazione per prima: il +5V_PI va dal connettore al fusibile, e' corto e non deve
    # trovare la zona gia' occupata.
    candidates = power + signal

    # i pad SMD di massa sul lato superiore devono scendere al piano di B.Cu con una via; quelli
    # sul lato inferiore (le resistenze di pull-down) ci stanno gia' sopra
    stitch_pads = []
    for plane in sorted(PLANE_NETS):
        pads_plane = [p for p in nets.get(plane, []) if F in p.copper and B not in p.copper]
        pads_plane.sort(key=lambda p: (p.y, p.x))
        stitch_pads.extend((p, plane) for p in pads_plane)

    def attempt(order):
        """Kruskal su tutte le coppie: una coppia gia' connessa si salta, una che non passa pure."""
        router = Router(board, grid, pads, base.copy())
        missing = [p for p, plane in stitch_pads if not router.stitch(p, plane)]
        parent = {pad.index: pad.index for pad in pads}

        def find(i):
            while parent[i] != i:
                parent[i] = parent[parent[i]]
                i = parent[i]
            return i

        for net, a, b in order:
            if find(a.index) == find(b.index):
                continue
            route = router.connect(net, a, b)
            if route is None:
                continue
            router.commit(route, a, b)
            parent[find(a.index)] = find(b.index)
        failed = sorted({net for net, group in nets.items() if net not in PLANE_NETS and len({find(p.index) for p in group}) > 1})
        return router, failed, missing

    best = None
    stuck = set()
    # Ogni tentativo parte da una scheda vuota. L'ordine dei net usa la lunghezza piu' un
    # rumore fisso per tentativo (seed costante, quindi deterministico): cambiando l'ordine
    # cambia chi trova strada, e con una sola passata golosa questo e' l'unico modo di
    # esplorare. I net rimasti aperti tornano davanti a tutti.
    for index in range(16):
        noise = random.Random(index)
        order = sorted(
            candidates,
            key=lambda c: (
                octile(c[1], c[2]) + (noise.uniform(0.0, 6.0) if index else 0.0) - (1000.0 if c[0] in stuck else 0.0),
                c[0],
            ),
        )
        router, failed, missing = attempt(order)
        print(f"tentativo {index + 1}: {len(failed)} net aperti, {len(missing)} cuciture mancanti {' '.join(failed)}", flush=True)
        score = (len(failed) + len(missing), len(router.vias), sum(math.hypot(t[4] - t[2], t[5] - t[3]) for t in router.tracks))
        if best is None or score < best[0]:
            best = (score, router, failed, missing)
        stuck = set(failed)
        if not failed and not missing:
            break

    _, router, failed, missing = best
    print(f"piste {len(router.tracks)}, vie {len(router.vias)}")
    if failed:
        print("NET NON TRACCIATI: " + ", ".join(failed))
    if missing:
        print("CUCITURE GND MANCANTI: " + ", ".join(p.name() for p in missing))

    router.write()
    pcbnew.SaveBoard(str(BOARD), board)

    filler = pcbnew.ZONE_FILLER(board)
    filler.Fill(board.Zones())
    pcbnew.SaveBoard(str(BOARD), board)

    angles = Counter()
    for track in board.GetTracks():
        if track.Type() != pcbnew.PCB_TRACE_T:
            continue
        s, e = track.GetStart(), track.GetEnd()
        angles[round(math.degrees(math.atan2(e.y - s.y, e.x - s.x)) % 180.0, 3)] += 1
    print("angoli: " + ", ".join(f"{a:g} gradi x{n}" for a, n in sorted(angles.items())))

    # un piano tagliato in due dal tracciato lascia rame isolato: il DRC lo chiama collegamento
    # aperto. Il conteggio dice se il piano e' rimasto intero.
    for zone in board.Zones():
        for layer in (pcbnew.F_Cu, pcbnew.B_Cu):
            if not zone.IsOnLayer(layer):
                continue
            polys = zone.GetFilledPolysList(layer)
            print(f"piano {zone.GetNetname()} su {board.GetLayerName(layer)}: {polys.OutlineCount()} isole")


if __name__ == "__main__":
    main()




