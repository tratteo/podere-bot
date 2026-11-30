"""Genera il PCB della scheda PodereBot IO, revisione B, partendo dal netlist dello schema.

Il contorno e i fori sono quelli del template HAT ufficiale (65 x 56 mm, fori M2,5 sul passo
58 x 49). Ogni componente ha una posizione scritta a mano: la scheda e' piena e il posto di ogni
pezzo dipende dalla funzione, quindi un impacchettatore automatico qui farebbe solo danni. La
griglia di occupazione resta come controllo: se due ingombri si sovrappongono lo script si ferma.

La posizione si indica con il centro di un pad di riferimento, non con il centro del footprint: e'
quello che si misura sul disegno e quello che conta per il tracciato.

Si esegue con la Python che KiCad porta con se', perche' serve il modulo pcbnew:

    "C:\\Users\\matteo\\AppData\\Local\\Programs\\KiCad\\10.0\\bin\\python.exe" layout.py

Richiede rev-b/build/netlist.net aggiornato (lo esporta scripts/build.ps1 -Netlist).
"""

from __future__ import annotations

import re
from pathlib import Path

import pcbnew

HERE = Path(__file__).resolve().parent
NETLIST = HERE.parent / "build" / "netlist.net"
BOARD = HERE / "poderebot-io.kicad_pcb"
FOOTPRINTS = Path(r"C:\Users\matteo\AppData\Local\Programs\KiCad\10.0\share\kicad\footprints")
LOCAL_LIBS = {"PodereBot": HERE / "libs" / "PodereBot.pretty"}

REVISION = "rev B"
DATE = "2026-11-30"

# coordinate assolute: l'angolo in alto a sinistra della scheda sta qui, come nel template HAT
ORIGIN_X = 100.0
ORIGIN_Y = 44.0
BOARD_W = 65.0
BOARD_H = 56.0
CORNER_R = 3.0

HOLES = [(3.5, 3.5), (61.5, 3.5), (3.5, 52.5), (61.5, 52.5)]

# J1 dal template HAT: centro (non pad 1), montato sotto
HEADER_POS = (8.37, 4.77, -90)

# Rele' impilati a passo 6,35 mm (25 nodi della griglia di instradamento): 1,35 mm d'aria fra i
# corpi da 5 mm. Finder monta gli stessi 34.51 a passo 6,2 nelle basi 93.xx affiancate.
RELAY_A1_X = 28.5
RELAY_Y0 = 8.85
RELAY_PITCH = 6.35

TERMINAL_Y = 51.5  # riga dei morsetti in basso
TERMINAL_X0 = 12.3  # pad 1 di J2
TERMINAL_PITCH = 11.684  # 46 nodi di griglia: ingombri da 11,58 mm, corpi da 10 mm con 1,7 mm d'aria
RIGHT_X = 60.19  # colonna dei morsetti a destra

# ref: (x, y, rotazione, pad di riferimento, lato). Coordinate del pad, relative alla scheda.
PLACEMENT: dict[str, tuple[float, float, float, str, str]] = {
    # driver a sinistra dei rele', uscite (piedini 18-10) rivolte verso le bobine
    "U1": (13.6, 14.8, 0, "1", "F"),
    # pull-down sotto U1, sul lato inferiore: ogni resistenza accanto al suo ingresso, massa sul piano
    **{f"R{n}": (15.65, 14.8 + (n - 1) * 2.54, 0, "1", "B") for n in range(1, 9)},
    # morsetti: J7 a sinistra con l'ingresso dei fili verso il bordo, J2-J5 in basso, J6/J8/J9 a destra
    "J7": (4.6, 10.6, 270, "1", "F"),
    # J10 sotto J7, sul bordo sinistro: il modulo rele' esterno si infila dall'alto, il cavo esce dal lato
    "J10": (2.5, 41.5, 0, "1", "F"),
    "J2": (TERMINAL_X0, TERMINAL_Y, 0, "1", "F"),
    "J3": (TERMINAL_X0 + TERMINAL_PITCH, TERMINAL_Y, 0, "1", "F"),
    "J4": (TERMINAL_X0 + 2 * TERMINAL_PITCH, TERMINAL_Y, 0, "1", "F"),
    "J5": (TERMINAL_X0 + 3 * TERMINAL_PITCH, TERMINAL_Y, 0, "1", "F"),
    "J6": (RIGHT_X, 19.94, 90, "1", "F"),
    "J8": (RIGHT_X, 32.54, 90, "1", "F"),
    "J9": (RIGHT_X, 45.14, 90, "1", "F"),
    # alimentazione
    "F1": (11.6, 8.07, 0, "1", "F"),
    # C1 accanto a J10, non sopra: il connettore a tre piedini ha bisogno dei suoi 8,7 mm sul bordo
    "C1": (7.2, 43.4, 0, "1", "F"),
    "C2": (13.3, 40.1, 0, "1", "F"),
    "C3": (17.4, 40.1, 0, "1", "F"),
    "R11": (13.3, 38.0, 0, "1", "F"),
    "D5": (19.0, 38.0, 0, "2", "F"),
    # serie del segnale HEATING: primo pad sul net GPIO18 a sinistra, secondo verso J10
    "R9": (13.2, 43.6, 0, "1", "F"),
    # 1-Wire: pull-up e protezione vicino al pin 7 del connettore, spostati a destra per lasciare
    # libere le sigle di J7 che arrivano fino a x 9,2
    "R12": (12.6, 11.8, 0, "1", "F"),
    "R13": (16.2, 11.8, 0, "1", "F"),
    "D6": (19.7, 11.8, 0, "1", "F"),
    "C4": (21.0, 9.9, 90, "1", "F"),
    **{f"K{n}": (RELAY_A1_X, RELAY_Y0 + (n - 1) * RELAY_PITCH, 0, "A1", "F") for n in range(1, 7)},
}

# i simboli di alimentazione dello schema non esistono sul PCB
SKIP = {"PWR1", "PWR2", "PWR3", "PWR4"}

NET_START = re.compile(r"^\s*\(net\s*$")
NET_NAME = re.compile(r'\(name "([^"]*)"\)')
REF = re.compile(r'\(ref "([^"]*)"\)')
PIN = re.compile(r'\(pin "([^"]*)"\)')
COMP = re.compile(r'\(comp\s*\(ref "([^"]+)"\)\s*\(value "[^"]*"\)\s*\(footprint "([^"]*)"\)', re.S)

# Passo della griglia di instradamento di route.py (10 mil), allineata al pad 1 di J1: ogni
# footprint viene spostato di meno di 0,13 mm perche' il suo pad di riferimento ci cada sopra.
ROUTE_GRID_NM = 254_000

# le etichette dello schema sono locali: KiCad prefissa i net con il foglio
GND = "/GND"
PLUS5 = "/+5V"

# KiCad 9+ vuole la direzione del ribaltamento, le versioni precedenti un booleano
FLIP = getattr(pcbnew, "FLIP_DIRECTION_LEFT_RIGHT", True)

# serigrafia: limiti JLCPCB, testo alto almeno 1 mm con tratto da 0,15
TEXT_H = 1.0
TEXT_W = 0.8
TEXT_T = 0.15
SILK_MIN_LINE = 0.15

# canale e segnale di ogni rele': (rele', uscita del driver, morsetto)
CHANNELS = {"K1": "OUT1", "K2": "OUT2", "K3": "OUT3", "K4": "OUT4", "K5": "OUT7", "K6": "OUT8"}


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
                name = match.group(1)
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


COMP_BLOCK = re.compile(r'\(comp\s*\(ref "([^"]+)"\)\s*\(value "([^"]*)"\)(.*?)\(tstamps "([0-9a-f-]{36})"\)', re.S)
FIELD = re.compile(r'\(field\s*\(name "([^"]+)"\)\s*"([^"]*)"\)')


def read_symbols(path: Path) -> dict[str, tuple[str, str, dict[str, str]]]:
    """Valore, UUID e campi di ogni simbolo: servono a legare ogni footprint al suo simbolo,
    cosi' il controllo di parita' fra schema e PCB del DRC ha senso."""
    text = path.read_text(encoding="utf-8")
    out = {}
    for ref, value, body, uuid in COMP_BLOCK.findall(text):
        fields = {name: val for name, val in FIELD.findall(body) if name != "Footprint"}
        out[ref] = (value, uuid, fields)
    return out


def link(fp, symbol: tuple[str, str, dict[str, str]]) -> None:
    value, uuid, fields = symbol
    fp.SetValue(value)
    fp.SetPath(pcbnew.KIID_PATH("/" + uuid))
    for name, val in fields.items():
        fp.SetField(name, val)
    for field in fp.GetFields():
        if field.GetName() not in ("Reference", "Value"):
            field.SetVisible(False)


def load_footprint(lib_id: str):
    lib, name = lib_id.split(":")
    folder = LOCAL_LIBS.get(lib, FOOTPRINTS / f"{lib}.pretty")
    fp = pcbnew.FootprintLoad(str(folder), name)
    if fp is None:
        raise SystemExit(f"footprint non trovato: {lib_id}")
    fp.SetFPID(pcbnew.LIB_ID(lib, name))
    return fp


def vec(x: float, y: float) -> pcbnew.VECTOR2I:
    return pcbnew.VECTOR2I(pcbnew.FromMM(ORIGIN_X + x), pcbnew.FromMM(ORIGIN_Y + y))


def place(fp, x: float, y: float, rot: float, anchor: str, side: str) -> None:
    """Porta il pad di riferimento in (x, y) con la rotazione voluta, sul lato voluto."""
    fp.SetPosition(pcbnew.VECTOR2I(0, 0))
    if side == "B":
        fp.Flip(fp.GetPosition(), FLIP)
    fp.SetOrientationDegrees(rot)
    pad = fp.FindPadByNumber(anchor)
    if pad is None:
        raise SystemExit(f"{fp.GetReference()}: pad {anchor} inesistente")
    offset = pad.GetPosition()
    target = vec(x, y)
    fp.SetPosition(pcbnew.VECTOR2I(target.x - offset.x, target.y - offset.y))


def courtyard(fp):
    layer = pcbnew.B_CrtYd if fp.IsFlipped() else pcbnew.F_CrtYd
    poly = fp.GetCourtyard(layer)
    box = poly.BBox() if poly.OutlineCount() else fp.GetBoundingBox(False)
    return (
        box.GetX() / 1e6 - ORIGIN_X,
        box.GetY() / 1e6 - ORIGIN_Y,
        box.GetRight() / 1e6 - ORIGIN_X,
        box.GetBottom() / 1e6 - ORIGIN_Y,
    )


def check_overlaps(board) -> list[str]:
    """Due courtyard sullo stesso lato che si toccano: errore di posizionamento."""
    boxes = []
    for fp in board.GetFootprints():
        boxes.append((fp.GetReference(), "B" if fp.IsFlipped() else "F", courtyard(fp)))
    problems = []
    for i, (ra, sa, a) in enumerate(boxes):
        for rb, sb, b in boxes[i + 1 :]:
            if sa != sb:
                continue
            if a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]:
                problems.append(f"{ra}/{rb}")
    for ref, _, (x0, y0, x1, y1) in boxes:
        if x0 < 0 or y0 < 0 or x1 > BOARD_W or y1 > BOARD_H:
            problems.append(f"{ref} fuori scheda")
    return problems


def main() -> None:
    if not NETLIST.exists():
        raise SystemExit(f"netlist mancante: {NETLIST}")

    nodes, footprints = read_netlist(NETLIST)
    symbols = read_symbols(NETLIST)
    pin_net = {(ref, pin): net for net, pins in nodes.items() for ref, pin in pins}

    board = pcbnew.BOARD()
    # Quattro strati: GND su In1.Cu e +5V su In2.Cu. Con sei rele' e otto segnali dal 2x20 a U1
    # due strati non bastano: la corsia fra J7 e U1 e' larga 3,5 mm e otto piste da 0,25 con 0,3
    # di spaziatura ne chiedono 4,4, quindi il router lasciava sempre un net aperto.
    board.SetCopperLayerCount(4)
    add_edge(board)
    add_holes(board)

    nets: dict[str, pcbnew.NETINFO_ITEM] = {}
    for name in sorted(nodes):
        # anche i piedini liberi hanno il loro net "unconnected-...": lo schema li assegna cosi'
        net = pcbnew.NETINFO_ITEM(board, name)
        board.Add(net)
        nets[name] = net

    parts = {ref: lib for ref, lib in footprints.items() if ref not in SKIP and lib}
    missing = sorted(set(parts) - set(PLACEMENT) - {"J1"})
    if missing:
        raise SystemExit("senza posizione: " + ", ".join(missing))

    # 1. J1 dal template HAT, montato sotto: flip prima della rotazione
    header = load_footprint(parts["J1"])
    header.SetReference("J1")
    link(header, symbols["J1"])
    board.Add(header)
    hx, hy, hrot = HEADER_POS
    header.SetPosition(vec(hx, hy))
    header.Flip(header.GetPosition(), FLIP)
    header.SetOrientationDegrees(hrot)

    # 2. tutto il resto, con la posizione scritta a mano
    for ref, (x, y, rot, anchor, side) in PLACEMENT.items():
        fp = load_footprint(parts[ref])
        fp.SetReference(ref)
        link(fp, symbols[ref])
        board.Add(fp)
        place(fp, x, y, rot, anchor, side)

    snap_to_route_grid(board)

    overlaps = check_overlaps(board)
    if overlaps:
        raise SystemExit("ingombri sovrapposti: " + ", ".join(overlaps))

    # 3. net sui pad
    for fp in board.GetFootprints():
        ref = fp.GetReference()
        for pad in fp.Pads():
            net = pin_net.get((ref, pad.GetNumber()))
            if net:
                pad.SetNet(nets[net])

    # 3b. I pad di massa dei footprint fitti (2x20 a passo 2,54, resistenze, DIP) non hanno
    # spazio per due razze termiche e resterebbero isolati nel piano: si collegano in pieno.
    dense = pcbnew.FromMM(3.0) ** 2
    for fp in board.GetFootprints():
        pads = list(fp.Pads())
        for pad in pads:
            if pad.GetNetname() != GND or len(pads) < 2:
                continue
            closest = min(
                (pad.GetPosition() - other.GetPosition()).SquaredEuclideanNorm()
                for other in pads
                if other is not pad
            )
            if closest < dense:
                pad.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_FULL)

    # 4. serigrafia
    silkscreen(board)

    # 5. piani interni: GND su In1.Cu, +5V su In2.Cu. I net di potenza non si tracciano, li
    # porta il piano; i pad SMD che ci devono scendere prendono una via in route.py.
    for layer, net_name in ((pcbnew.In1_Cu, GND), (pcbnew.In2_Cu, PLUS5)):
        plane = nets.get(net_name)
        if plane is None:
            continue
        zone = pcbnew.ZONE(board)
        zone.SetLayer(layer)
        zone.SetNet(plane)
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
        pad = fp.FindPadByNumber(PLACEMENT[ref][3])
        pos = pad.GetPosition()
        dx = round((pos.x - origin.x) / ROUTE_GRID_NM) * ROUTE_GRID_NM + origin.x - pos.x
        dy = round((pos.y - origin.y) / ROUTE_GRID_NM) * ROUTE_GRID_NM + origin.y - pos.y
        fp.Move(pcbnew.VECTOR2I(int(dx), int(dy)))


# ---- serigrafia ------------------------------------------------------------------


def text(board, value: str, x: float, y: float, angle: float = 0.0, layer=pcbnew.F_SilkS, justify: str = "center"):
    item = pcbnew.PCB_TEXT(board)
    item.SetText(value)
    item.SetLayer(layer)
    item.SetTextSize(pcbnew.VECTOR2I(pcbnew.FromMM(TEXT_W), pcbnew.FromMM(TEXT_H)))
    item.SetTextThickness(pcbnew.FromMM(TEXT_T))
    item.SetHorizJustify(
        {"left": pcbnew.GR_TEXT_H_ALIGN_LEFT, "right": pcbnew.GR_TEXT_H_ALIGN_RIGHT}.get(
            justify, pcbnew.GR_TEXT_H_ALIGN_CENTER
        )
    )
    item.SetVertJustify(pcbnew.GR_TEXT_V_ALIGN_CENTER)
    item.SetTextAngleDegrees(angle)
    if layer == pcbnew.B_SilkS:
        item.SetMirrored(True)
    item.SetPosition(vec(x, y))
    board.Add(item)
    return item


def pad_xy(board, ref: str, number: str) -> tuple[float, float]:
    pos = board.FindFootprintByReference(ref).FindPadByNumber(number).GetPosition()
    return pos.x / 1e6 - ORIGIN_X, pos.y / 1e6 - ORIGIN_Y


def silkscreen(board) -> None:
    # le sigle dei footprint vanno via: al loro posto etichette scritte per chi monta e collega
    for fp in board.GetFootprints():
        fp.Reference().SetVisible(False)
        fp.Value().SetVisible(False)
        for item in fp.GraphicalItems():
            if item.GetLayer() in (pcbnew.F_SilkS, pcbnew.B_SilkS) and item.Type() == pcbnew.PCB_SHAPE_T:
                if item.GetWidth() < pcbnew.FromMM(SILK_MIN_LINE):
                    item.SetWidth(pcbnew.FromMM(SILK_MIN_LINE))
        # il triangolino del pin 1 dei morsetti sta sul lato dei fili, contro il bordo: lo
        # sostituiscono le sigle dei piedini
        if fp.GetReference().startswith("J") and fp.GetReference() != "J1":
            for item in list(fp.GraphicalItems()):
                if item.GetLayer() == pcbnew.F_SilkS and item.Type() == pcbnew.PCB_SHAPE_T and item.GetShape() == pcbnew.SHAPE_T_POLY:
                    fp.Remove(item)

    # morsetti in basso: nome sopra, NO/COM sopra ciascun foro
    bottom = {"J2": "J2 LUCI", "J3": "J3 CANC. AUTO", "J4": "J4 CANC. PED.", "J5": "J5 CALDAIA"}
    for ref, title in bottom.items():
        x1, y1 = pad_xy(board, ref, "1")
        x2, _ = pad_xy(board, ref, "2")
        text(board, title, (x1 + x2) / 2.0, y1 - 6.2)
        text(board, "NO", x1, y1 - 4.95)
        text(board, "COM", x2, y1 - 4.95)

    # morsetti a destra: due righe verticali nel canale fra rele' e morsetti
    right = {"J6": ("J6 SONDA", {"1": "3V3", "2": "GND", "3": "DATA"}),
             "J8": ("J8 AUX 1", {"1": "NO", "2": "COM"}),
             "J9": ("J9 AUX 2", {"1": "NO", "2": "COM"})}
    for ref, (title, pins) in right.items():
        ys = []
        for number, label in pins.items():
            x, y = pad_xy(board, ref, number)
            ys.append(y)
            text(board, label, x - 5.3, y, angle=90)
        text(board, title, x - 6.6, (min(ys) + max(ys)) / 2.0, angle=90)

    # J7: una sigla accanto a ogni piedino, il nome sotto il morsetto
    labels = {"1": "+5V", "2": "GND", "3": "L1", "4": "L2", "5": "CALD", "6": "RIS"}
    for number, label in labels.items():
        x, y = pad_xy(board, "J7", number)
        text(board, label, x + 4.7, y, justify="left")
    x6, y6 = pad_xy(board, "J7", "6")
    text(board, "J7 COMANDO", 4.6, y6 + 3.65)

    # J10: tre piedini in colonna sul bordo sinistro, sigla ruotata accanto a ciascuno. Le sigle
    # stanno nella striscia fra i pad e C1, larga abbastanza per un testo da 1 mm ma non per uno
    # orizzontale di quattro caratteri.
    for number, label in {"1": "+5V", "2": "CALD", "3": "GND"}.items():
        x, y = pad_xy(board, "J10", number)
        text(board, label, x + 2.37, y, angle=90)
    text(board, "J10 RELE EST", 4.6, 44.1, angle=90, layer=pcbnew.B_SilkS)

    # R9, la resistenza in serie del segnale del modulo rele'
    x, y = pad_xy(board, "R9", "1")
    text(board, "R9 100", x + 0.95, y - 1.65)

    # rele': sigla e canale del driver dentro il contorno (si leggono al montaggio)
    for ref, channel in CHANNELS.items():
        x, y = pad_xy(board, ref, "A1")
        text(board, f"{ref} {channel}", x + 6.1, y + 2.05)

    # driver, connettore, alimentazione
    x, y = pad_xy(board, "U1", "1")
    text(board, "U1", x + 3.81, y + 10.16, angle=90)
    x, y = pad_xy(board, "J1", "1")
    text(board, "PIN 1", x - 1.07, y + 1.83)
    x, y = pad_xy(board, "F1", "1")
    text(board, "F1", x + 2.55, y)
    x, y = pad_xy(board, "D5", "2")
    text(board, "PWR", x + 1.6, y, justify="left")

    text(board, "SELV", 20.0, 45.4)

    # sul lato inferiore: titolo, data e avvertenza (al rovescio, si legge girando la scheda)
    text(board, f"PODEREBOT IO {REVISION}", 34.0, 44.0, layer=pcbnew.B_SilkS)
    text(board, DATE, 34.0, 45.6, layer=pcbnew.B_SilkS)
    text(board, "SELV - NIENTE 230 V", 34.0, 47.2, layer=pcbnew.B_SilkS)
    text(board, "R1-R8 10k", 17.8, 37.3, layer=pcbnew.B_SilkS)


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
        # solo meccanica: non ha un simbolo nello schema
        fp.SetBoardOnly(True)
        fp.SetPosition(vec(hx, hy))
        board.Add(fp)


if __name__ == "__main__":
    main()
