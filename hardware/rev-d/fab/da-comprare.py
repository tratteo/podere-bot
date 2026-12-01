"""Foglio con i pezzi della revisione D che non monta JLCPCB: si comprano a parte e si saldano a mano.

    python hardware/rev-d/fab/da-comprare.py

Genera `da-comprare.xlsx`: un foglio per i pezzi della scheda, uno per la minuteria del case, uno con
i totali e lo stato di ogni riga da spuntare quando il pezzo arriva.
"""

from __future__ import annotations

from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

HERE = Path(__file__).resolve().parent
OUT = HERE / "da-comprare.xlsx"

# pezzi della scheda che JLCPCB non monta: con i soli file -smd restano fuori anche i dieci a foro
# passante, che quindi si comprano a parte come i relè e il connettore
SCHEDA = [
    ("U1", "Driver 8 canali DMOS, DIP-18", "TBD62083APG", 1, 1.83, "LCSC",
     "https://www.lcsc.com/product-detail/C114143.html",
     "LCSC C114143, Toshiba, 1,99 USD. Con i file solo SMD non lo monta JLCPCB."),
    ("F1", "Polifusibile radiale 1,1 A", "MF-R110", 1, 0.15, "LCSC",
     "https://www.lcsc.com/product-detail/C208481.html",
     "LCSC C208481, Bourns, 0,16 USD."),
    ("C1", "Elettrolitico 470 uF 10 V, Ø6,3 x 11 mm, 105 C", "10YXJ470M6.3X11", 1, 0.07, "LCSC",
     "https://www.lcsc.com/product-detail/C432359.html",
     "LCSC C432359, Rubycon YXJ, 0,07 USD. Entra nel footprint da 6,3."),
    ("J2 J3 J4 J5 J8 J9", "Morsetto a vite 2 vie, passo 5,0 mm", "KF301-5.0-2P", 6, 0.0938, "LCSC",
     "https://www.lcsc.com/product-detail/C474881.html",
     "LCSC C474881, 0,10 USD. JLCPCB li sposta fuori dai pad, quindi si saldano a mano."),
    ("J6, J7", "Morsetto a vite 3 vie, passo 5,0 mm", "KF301-5.0-3P", 3, 0.1288, "LCSC",
     "https://www.lcsc.com/product-detail/C474882.html",
     "LCSC C474882, 0,14 USD. 1 per J6 più 2 affiancati al posto del 6 vie di J7, che non esiste a catalogo."),
    ("K1-K6", "Relè Finder serie 32, 1 NA 6 A, bobina 5 V", "32.21.7.005.4300", 6, 4.99, "Cariati",
     "https://www.cariatielettronica.eu/it/5v/7784-rele-322170054300-bobina-5v-dc-spst-6a-30vdc-250vac-4-pin-finder-finder-7427066581251.html",
     "10 pezzi disponibili, ne servono 6. Non è nel catalogo LCSC."),
    ("J1", "Connettore femmina 2x20, passo 2,54, corpo 8,5 mm", "2x20 femmina", 1, 14.99, "Amazon",
     "https://www.amazon.it/dp/B0G1RWFBCJ",
     "Confezione da 5 pezzi, se ne usa 1. Deve avere il corpo da 8,5 mm."),
]

# minuteria per montare scheda e case: prezzi non verificati
CASE = [
    ("4", "Distanziale M2,5 femmina-femmina, 11 mm", "fra Raspberry e scheda"),
    ("4", "Distanziale M2,5 maschio-femmina, 20 mm, maschio da almeno 5 mm", "sopra la scheda, regge il coperchio"),
    ("4", "Vite M2,5 x 10, testa bombata ISO 7380 o DIN 7985", "dal fondo del case"),
    ("4", "Vite M2,5 x 6", "dal coperchio nei distanziali"),
    ("2", "Passacavo in gomma per foro da 8 mm", "lato sinistro: cavo J7 e cavetto J10"),
    ("1 conf.", "Puntalini isolati 0,25-0,5 mm2", "estremità dei fili nei morsetti"),
    ("1", "Cavo Dupont femmina-femmina a 3 fili, 20 cm", "solo se si usa J10"),
    ("2", "Tasselli e viti da 4 mm", "fissaggio a muro"),
]


def main() -> None:
    wb = Workbook()
    head_fill = PatternFill("solid", fgColor="D9E1F2")
    total_fill = PatternFill("solid", fgColor="FFF2CC")
    bold = Font(bold=True)

    ws = wb.active
    ws.title = "Da saldare"
    cols = ["Rif.", "Componente", "MPN", "Qta", "Prezzo", "Totale", "Fornitore", "Link", "Arrivato", "Note"]
    ws.append(cols)
    row = 2
    for ref, nome, mpn, qta, prezzo, fornitore, url, note in SCHEDA:
        ws.append([ref, nome, mpn, qta, prezzo, round(qta * prezzo, 2), fornitore, url, "", note])
        ws.cell(row=row, column=8).hyperlink = url
        row += 1
    ws.append(["", "Totale", "", "", "", round(sum(q * p for _, _, _, q, p, _, _, _ in SCHEDA), 2), "", "", "", ""])
    for c in range(1, len(cols) + 1):
        ws.cell(row=ws.max_row, column=c).fill = total_fill
        ws.cell(row=ws.max_row, column=c).font = bold

    for c in range(1, len(cols) + 1):
        cell = ws.cell(row=1, column=c)
        cell.font = bold
        cell.fill = head_fill
        cell.alignment = Alignment(wrap_text=True, vertical="center")
    for i, w in enumerate([8, 44, 24, 6, 10, 10, 12, 60, 10, 70], start=1):
        ws.column_dimensions[get_column_letter(i)].width = w
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = f"A1:J{ws.max_row}"

    mech = wb.create_sheet("Minuteria case")
    mech.append(["Qta", "Pezzo", "Dove va", "Comprato"])
    for qta, pezzo, dove in CASE:
        mech.append([qta, pezzo, dove, ""])
    for c in range(1, 5):
        mech.cell(row=1, column=c).font = bold
        mech.cell(row=1, column=c).fill = head_fill
    for col, w in zip("ABCD", [8, 58, 44, 12]):
        mech.column_dimensions[col].width = w

    tot = wb.create_sheet("Totali")
    tot.append(["Voce", "Euro"])
    tot.append(["Pezzi della scheda da saldare", round(sum(q * p for _, _, _, q, p, _, _, _ in SCHEDA), 2)])
    tot.append(["Minuteria del case", "da verificare"])
    for c in range(1, 3):
        tot.cell(row=1, column=c).font = bold
        tot.cell(row=1, column=c).fill = head_fill
    tot.column_dimensions["A"].width = 38
    tot.column_dimensions["B"].width = 14

    wb.save(OUT)
    print(f"scritto {OUT}")


if __name__ == "__main__":
    main()
