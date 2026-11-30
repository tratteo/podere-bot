"""Genera il PCB della scheda PodereBot IO, revisione D, partendo dal netlist dello schema.

Contorno 80 x 60 mm. Il Raspberry occupa la parte destra della scheda (x 15..80 nel riferimento
della scheda, cioe' il Pi spostato di 15 mm dal bordo sinistro), quindi i 15 mm in piu' stanno
tutti oltre il bordo micro-SD e i 4 mm in piu' oltre la fila dei morsetti. I quattro fori M2,5
restano sul passo 58 x 49 e alla stessa distanza dal pad 1 di J1 della revisione B: la scheda si
infila sul connettore 2x20 del Pi esattamente come la rev B.

Ogni componente ha una posizione scritta a mano: la scheda e' piena e il posto di ogni pezzo
dipende dalla funzione, quindi un impacchettatore automatico qui farebbe solo danni. La griglia di
occupazione resta come controllo: se due ingombri si sovrappongono lo script si ferma.

La posizione si indica con il centro di un pad di riferimento, non con il centro del footprint: e'
quello che si misura sul disegno e quello che conta per il tracciato.

Due strati di rame con piano di massa su B.Cu (vedi README.md, D5).

Si esegue con la Python che KiCad porta con se', perche' serve il modulo pcbnew:

    "C:\\Users\\matteo\\AppData\\Local\\Programs\\KiCad\\10.0\\bin\\python.exe" layout.py

Richiede rev-d/build/netlist.net aggiornato (lo esporta scripts/build.ps1 -Netlist).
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

REVISION = "rev D"
DATE = "2026-11-30"

# coordinate assolute: l'angolo in alto a sinistra della scheda sta qui
ORIGIN_X = 100.0
ORIGIN_Y = 44.0
BOARD_W = 80.0
BOARD_H = 60.0
CORNER_R = 3.0

# passo 58 x 49, spostato di 15 mm in x come il Pi e di 7,5 mm dal bordo inferiore: la distanza
# dal pad 1 di J1 e' identica alla revisione B (4,87 / 1,27 e 53,13 / 47,73)
HOLES = [(18.5, 3.5), (76.5, 3.5), (18.5, 52.5), (76.5, 52.5)]

# J1 dal template HAT: il pad 1 (non il centro) finisce in (23,37; 4,77), cioe' 15 mm piu' a
# destra della revisione B. Gli altri 39 piedini seguono a 2,54 mm
HEADER_POS = (23.37, 4.77, -90)

# Rele' Finder 32.21 in due colonne da tre, passo 12,8 in y: i corpi sono 20,9 x 10,6. La colonna
# destra sta 1 mm piu' a sinistra che nella rev C (1,2 mm d'aria fra le colonne) per fare posto ai
# morsetti del bordo destro, girati con l'ingresso dei fili verso il bordo.
RELAY_A1_X = (26.2, 48.2)
RELAY_Y0 = 19.2
RELAY_PITCH = 12.8

# morsetti in basso: J2-J5. Il primo sta a x 25,5 perche' il foro in (18,5; 52,5) ha 3 mm di
# ingombro e il corpo del morsetto comincia 3,54 mm a sinistra del pad 1
TERMINAL_Y = 52.3
TERMINAL_X = (25.5, 37.5, 49.5, 61.5)

# morsetti sul bordo destro, in colonna: J6 (1-Wire), J8 e J9 (contatti di K5 e K6). Ruotati di 90
# gradi, con l'ingresso dei fili verso il bordo destro: il piedino 1 e' quello in basso. I pad stanno
# a x 72,1, a sinistra dell'header PoE del Pi (x 74..79, y 7..12,2 nel riferimento della scheda),
# dove le code saldate toccherebbero i suoi piedini. Il corpo di J6 puo' passarci sopra, i pad no.
RIGHT_X = 72.1

# ref: (x, y, rotazione, pad di riferimento, lato). Coordinate del pad, relative alla scheda.
PLACEMENT: dict[str, tuple[float, float, float, str, str]] = {
    # driver in verticale a sinistra dei rele': ingressi (piedini 1-8) sulla colonna sinistra,
    # uscite (18-11) sulla destra rivolte verso le bobine
    "U1": (14.8, 12.0, 0, "1", "F"),
    # pull-down sotto U1, fra le due colonne di piedini del DIP: uno per ingresso, massa sul piano
    **{f"R{n}": (18.3, 13.3 + (n - 1) * 2.54, 0, "1", "B") for n in range(1, 9)},
    # morsetti: ingresso dei fili sempre verso il bordo. J7 a sinistra (270), J2-J5 in basso (0),
    # J6/J8/J9 in colonna sul bordo destro (90, pad di riferimento il piedino 1, in basso)
    "J7": (4.6, 10.6, 270, "1", "F"),
    "J2": (TERMINAL_X[0], TERMINAL_Y, 0, "1", "F"),
    "J3": (TERMINAL_X[1], TERMINAL_Y, 0, "1", "F"),
    "J4": (TERMINAL_X[2], TERMINAL_Y, 0, "1", "F"),
    "J5": (TERMINAL_X[3], TERMINAL_Y, 0, "1", "F"),
    "J6": (RIGHT_X, 19.8, 90, "1", "F"),
    "J8": (RIGHT_X, 31.85, 90, "1", "F"),
    "J9": (RIGHT_X, 43.9, 90, "1", "F"),
    # J10 in basso a sinistra, sotto J7: il cavetto del modulo esterno si infila dall'alto
    "J10": (3.0, 45.0, 0, "1", "F"),
    # alimentazione: il fusibile e' nella fascia in alto, il +5V scende dal corridoio fra le due
    # colonne di rele' e li' si divide
    "F1": (28.5, 8.4, 0, "1", "F"),
    "C1": (8.5, 54.5, 0, "1", "F"),
    "C2": (17.5, 37.0, 0, "1", "F"),
    "C3": (21.3, 37.0, 0, "1", "F"),
    "R11": (16.0, 39.4, 0, "1", "F"),
    "D5": (22.1, 39.4, 0, "2", "F"),
    # serie del segnale SIG: primo pad sul net GPIO18 a sinistra, secondo verso J10
    "R9": (11.5, 44.5, 0, "1", "F"),
    # 1-Wire: pull-up, serie e protezione nella fascia in alto, verso J6
    "R12": (46.5, 8.4, 0, "1", "F"),
    "R13": (50.0, 8.4, 0, "1", "F"),
    "D6": (53.5, 8.4, 0, "1", "F"),
    "C4": (57.4, 8.4, 0, "1", "F"),
    # rele': K1-K3 nella colonna sinistra, K4-K6 in quella destra
    "K1": (RELAY_A1_X[0], RELAY_Y0, 0, "A1", "F"),
    "K2": (RELAY_A1_X[0], RELAY_Y0 + RELAY_PITCH, 0, "A1", "F"),
    "K3": (RELAY_A1_X[0], RELAY_Y0 + 2 * RELAY_PITCH, 0, "A1", "F"),
    "K4": (RELAY_A1_X[1], RELAY_Y0, 0, "A1", "F"),
    "K5": (RELAY_A1_X[1], RELAY_Y0 + RELAY_PITCH, 0, "A1", "F"),
    "K6": (RELAY_A1_X[1], RELAY_Y0 + 2 * RELAY_PITCH, 0, "A1", "F"),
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

# KiCad 9+ vuole la direzione del ribaltamento, le versioni precedenti un booleano
FLIP = getattr(pcbnew, "FLIP_DIRECTION_LEFT_RIGHT", True)

# serigrafia: limiti JLCPCB, testo alto almeno 1,2 mm con tratto da 0,15
TEXT_H = 1.2
TEXT_W = 1.0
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
    # Due strati: piano di massa su B.Cu, segnali e +5V su F.Cu e B.Cu. Vedi README.md D5.
    board.SetCopperLayerCount(2)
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

    # R9 non si monta di default: il PCB deve dire lo stesso dello schema, altrimenti il controllo
    # di parita' del DRC segnala due "Do not populate" diversi fra simbolo e footprint.
    r9 = board.FindFootprintByReference("R9")
    if r9 is not None:
        r9.SetDNP(True)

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

    # 5. piano di massa su B.Cu. Il +5V si traccia: due strati non bastano per un piano anche
    # del 5 V, e con 240 mA una pista da 0,5 mm basta e avanza.
    plane = nets.get(GND)
    if plane is not None:
        zone = pcbnew.ZONE(board)
        zone.SetLayer(pcbnew.B_Cu)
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

    # Scritte generiche: la serigrafia dice che cos'e' un morsetto (il contatto di quale rele', il
    # bus, le uscite), non a cosa serve nel podere, cosi' la scheda va bene anche per altri usi.
    # L'uso nel podere sta in pinout.md.

    # morsetti in basso: il nome sotto il corpo, nella striscia di 4 mm oltre i morsetti, e
    # NO/COM sopra, nella fascia libera fra i contatti dei rele' e il corpo del morsetto
    bottom = {"J2": "J2 K1", "J3": "J3 K2", "J4": "J4 K3", "J5": "J5 K4"}
    for ref, title in bottom.items():
        x1, y1 = pad_xy(board, ref, "1")
        x2, _ = pad_xy(board, ref, "2")
        text(board, title, (x1 + x2) / 2.0, 58.6)
        text(board, "NO", x1, y1 - 5.3)
        text(board, "COM", x2, y1 - 5.3)

    # morsetti a destra: due righe verticali fra il lato dei fili e il bordo della scheda (3,2 mm
    # liberi), la prima per i piedini, la seconda per il nome. Si leggono mentre si collega.
    right = {"J6": ("J6 1-WIRE", {"1": "3V3", "2": "GND", "3": "DATA"}),
             "J8": ("J8 K5", {"1": "NO", "2": "COM"}),
             "J9": ("J9 K6", {"1": "NO", "2": "COM"})}
    for ref, (title, pins) in right.items():
        ys = []
        for number, label in pins.items():
            x, y = pad_xy(board, ref, number)
            ys.append(y)
            text(board, label, x + 5.0, y, angle=90)
        text(board, title, x + 6.55, (min(ys) + max(ys)) / 2.0, angle=90)

    # J7: una sigla accanto a ogni piedino, il nome sotto il morsetto. OC1 e OC2 sono le uscite
    # open collector OUT5 e OUT6 del driver (chiudono a massa); LIB sono morsetti senza
    # collegamento sul PCB, solo punti di serraggio
    labels = {"1": "+5V", "2": "GND", "3": "OC1", "4": "OC2", "5": "LIB", "6": "LIB"}
    for number, label in labels.items():
        x, y = pad_xy(board, "J7", number)
        text(board, label, x + 4.6, y, justify="left")
    _, y6 = pad_xy(board, "J7", "6")
    text(board, "J7 USCITE", 1.2, y6 + 3.6, justify="left")

    # J10: tre piedini in colonna sul bordo sinistro, sigla a destra di ciascuno. SIG segue GPIO18
    # attraverso R9 (non montata di default)
    for number, label in {"1": "+5V", "2": "SIG", "3": "GND"}.items():
        x, y = pad_xy(board, "J10", number)
        text(board, label, x + 2.2, y, justify="left")
    x1, y1 = pad_xy(board, "J10", "1")
    text(board, "J10 SEGNALE", 1.6, y1 - 2.6, justify="left")

    # R9, la resistenza in serie del segnale: solo la sigla, il valore sta nella BOM
    text(board, "R9", 14.8, 44.5, justify="left")

    # rele': sigla e canale del driver nella fascia d'aria sopra ogni corpo (per la prima fila la
    # fascia in alto, per la seconda e la terza il corridoio di 2,2 mm fra due file)
    for ref, channel in CHANNELS.items():
        x, y = pad_xy(board, ref, "A1")
        row = (round(y) - 19) // 13
        # la colonna destra e' 1 mm piu' a sinistra: 15,1 tiene la scritta dove stava nella rev C,
        # lontana dai pad di C4
        dx = 15.3 if ref in ("K1", "K2", "K3") else 15.1
        dy = -9.9 if row == 0 else -10.2
        text(board, f"{ref} {channel}", x + dx, y + dy)

    # driver, connettore, alimentazione
    text(board, "U1", 11.4, 33.4)
    text(board, "PIN 1", 22.0, 7.0)
    x, y = pad_xy(board, "F1", "1")
    text(board, "F1", x + 2.6, 6.7)
    text(board, "PWR", 19.0, 41.9)
    # a destra del condensatore: sopra, alla stessa altezza, c'e' la sigla GND di J10
    text(board, "C1", 13.5, 54.5, justify="left")
    text(board, "C2", 17.5, 35.0)
    text(board, "C3", 21.3, 35.0)
    text(board, "R11", 16.0, 41.4)
    # solo le sigle: con i valori le quattro scritte si sovrapponevano (3,5 mm fra i pezzi)
    for ref in ("R12", "R13", "D6", "C4"):
        x, y = pad_xy(board, ref, "1")
        text(board, ref, x + 0.9, 6.7)

    text(board, "SELV", 3.0, 56.5)

    # sul lato inferiore: titolo, data e avvertenza (al rovescio, si legge girando la scheda),
    # nella fascia libera fra i contatti dei rele' e i morsetti
    text(board, f"PODEREBOT IO {REVISION}", 27.0, 46.6, layer=pcbnew.B_SilkS)
    text(board, DATE, 27.0, 48.1, layer=pcbnew.B_SilkS)
    text(board, "SELV - NIENTE 230 V", 30.0, 49.6, layer=pcbnew.B_SilkS)
    text(board, "R1-R8 10k", 19.5, 42.0, layer=pcbnew.B_SilkS)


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





