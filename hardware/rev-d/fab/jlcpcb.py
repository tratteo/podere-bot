"""Genera la distinta di montaggio per JLCPCB: BOM e file delle posizioni.

Scrive quattro file in `jlcpcb/`:

- `bom-full.csv` + `cpl-full.csv`: tutti i 27 pezzi che JLCPCB può montare (SMD e foro passante);
- `bom-smd.csv` + `cpl-smd.csv`: solo i 16 SMD, che JLCPCB monta sempre senza chiedere nulla.

Restano fuori per scelta: i sei relè Finder e il connettore 2x20 femmina (non sono nel catalogo
LCSC, si comprano altrove), R9 (DNP, si salda solo per la modalità C) e J10 (1x3, opzionale).

Convenzioni JLCPCB: X e Y in millimetri con origine nell'angolo in basso a sinistra della scheda e
Y verso l'alto (KiCad lo ha verso il basso, quindi Y viene ribaltata); strato `Top`/`Bottom`;
rotazione in gradi come sul PCB. Nell'anteprima di JLCPCB conviene comunque guardare che i pezzi
non siano ruotati: alcuni footprint richiedono uno scostamento di 90 o 180 gradi.

    python hardware/rev-d/fab/jlcpcb.py
"""

from __future__ import annotations

import csv
from pathlib import Path

import pcbnew

HERE = Path(__file__).resolve().parent
BOARD = HERE.parent / "kicad" / "poderebot-io.kicad_pcb"
OUT = HERE / "jlcpcb"

ORIGIN_X = 100.0
ORIGIN_Y = 44.0
BOARD_H = 60.0

# codice LCSC -> codice del produttore, che va nel Comment della distinta
MPN = {
    "C114143": "TBD62083APG",
    "C208481": "MF-R110",
    "C432359": "10YXJ470M6.3X11",
    "C15850": "CL21A106KAYNNNE",
    "C49678": "CC0805KRX7R9BB104",
    "C598285": "KP-2012SURCK",
    "C20617915": "H3V3HD3B",
    "C17414": "0805W8F1002T5E",
    "C17513": "0805W8F1001T5E",
    "C17673": "0805W8F4701T5E",
    "C17408": "0805W8F1000T5E",
    "C474881": "KF301-5.0-2P",
    "C474882": "KF301-5.0-3P",
}

# riferimento -> codice LCSC. R9 non c'è: è DNP.
LCSC = {
    "U1": "C114143",
    "F1": "C208481",
    "C1": "C432359",
    "C2": "C15850",
    "C3": "C49678",
    "C4": "C49678",
    "D5": "C598285",
    "D6": "C20617915",
    "R1": "C17414", "R2": "C17414", "R3": "C17414", "R4": "C17414",
    "R5": "C17414", "R6": "C17414", "R7": "C17414", "R8": "C17414",
    "R11": "C17513",
    "R12": "C17673",
    "R13": "C17408",
}
for _ref in ("J2", "J3", "J4", "J5", "J8", "J9"):
    LCSC[_ref] = "C474881"
# J7 no: il footprint a 6 vie non può ospitare due blocchi da 3, e il 6 vie 5,0 mm non è a catalogo.
LCSC["J6"] = "C474882"

# pezzi a foro passante: con questi JLCPCB può chiedere di più o rifiutarli, gli SMD no
THT = {"U1", "F1", "C1", "J2", "J3", "J4", "J5", "J6", "J7", "J8", "J9"}

# componenti montati sul lato inferiore: JLCPCB li monta in una seconda passata
def side(fp) -> str:
    return "Bottom" if fp.IsFlipped() else "Top"


def bom_value(fp) -> str:
    # il Comment è il codice di quello che si compra davvero (H3V3HD3B, non il vecchio PESD3V3L1BA)
    return MPN.get(LCSC[fp.GetReference()], fp.GetValue())


def pad_center(fp) -> tuple[float, float]:
    """Centro dell'ingombro dei pad saldati: è quello che JLCPCB vuole in Mid X / Mid Y.

    L'origine del footprint (che KiCad dà con GetPosition) per i morsetti è il pin 1 e per il DIP è
    il primo piedino: usarla lascia ogni pezzo spostato di 2-3 mm. I fori non metallizzati restano
    fuori dal calcolo, come chiede JLCPCB.
    """
    x0 = y0 = float("inf")
    x1 = y1 = float("-inf")
    for pad in fp.Pads():
        if pad.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH:
            continue
        box = pad.GetBoundingBox()
        x0 = min(x0, box.GetX())
        y0 = min(y0, box.GetY())
        x1 = max(x1, box.GetRight())
        y1 = max(y1, box.GetBottom())
    if x0 == float("inf"):
        pos = fp.GetPosition()
        return pos.x / 1e6, pos.y / 1e6
    return (x0 + x1) / 2e6, (y0 + y1) / 2e6


def main() -> None:
    board = pcbnew.LoadBoard(str(BOARD))
    OUT.mkdir(exist_ok=True)

    rows = []
    for fp in board.GetFootprints():
        ref = fp.GetReference()
        if ref not in LCSC:
            continue
        pos = fp.GetPosition()
        cx, cy = pad_center(fp)
        rows.append({
            "ref": ref,
            "value": bom_value(fp),
            "footprint": fp.GetFPID().GetUniStringLibItemName(),
            "lcsc": LCSC[ref],
            # centro dei pad: relativo all'angolo della scheda e assoluto come nei Gerber
            "x": round(cx - ORIGIN_X, 3),
            "y": round(BOARD_H - (cy - ORIGIN_Y), 3),
            "xa": round(cx, 3),
            "ya": round(-cy, 3),
            "layer": side(fp),
            "rot": round(fp.GetOrientationDegrees(), 1),
            "tht": ref in THT,
        })

    missing = sorted(set(LCSC) - {r["ref"] for r in rows})
    if missing:
        raise SystemExit("sulla scheda non ci sono: " + ", ".join(missing))

    def write(name: str, subset: list[dict]) -> None:
        # BOM raggruppata: stessa parte, stesso LCSC, stessa impronta -> una riga
        groups: dict[tuple, list[str]] = {}
        for r in sorted(subset, key=lambda r: r["ref"]):
            groups.setdefault((r["value"], r["footprint"], r["lcsc"]), []).append(r["ref"])
        with (OUT / f"bom-{name}.csv").open("w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["Comment", "Designator", "Footprint", "LCSC Part #"])
            for (value, footprint, lcsc), refs in sorted(groups.items(), key=lambda kv: kv[1][0]):
                w.writerow([value, ",".join(refs), footprint, lcsc])
        for suffix, keys in (("", ("x", "y")), ("-absolute", ("xa", "ya"))):
            with (OUT / f"cpl-{name}{suffix}.csv").open("w", newline="", encoding="utf-8") as f:
                w = csv.writer(f)
                w.writerow(["Designator", "Mid X", "Mid Y", "Layer", "Rotation"])
                for r in sorted(subset, key=lambda r: r["ref"]):
                    w.writerow([r["ref"], f"{r[keys[0]]:.3f}", f"{r[keys[1]]:.3f}", r["layer"], f"{r['rot']}"])

    write("full", rows)
    write("smd", [r for r in rows if not r["tht"]])

    bottom = sorted(r["ref"] for r in rows if r["layer"] == "Bottom")
    print(f"{len(rows)} pezzi, {len(rows) - len([r for r in rows if r['tht']])} SMD e "
          f"{len([r for r in rows if r['tht']])} a foro passante")
    print("lato inferiore: " + ", ".join(bottom))
    for name in ("full", "smd"):
        print(f"  jlcpcb/bom-{name}.csv, jlcpcb/cpl-{name}.csv")


if __name__ == "__main__":
    main()
