"""Hub degli acquisti della revisione D: tutto quello che serve per scheda, case e sensori ESP, per fornitore.

    python hardware/rev-d/fab/da-comprare.py

Genera `da-comprare.xlsx`:
- "Hub": una riga per ogni pezzo, raggruppata per fornitore (JLCONE, LCSC, Cariati, Amazon, Tecnomat,
  già in casa), con quantità, prezzo, link o file da caricare e una colonna Stato da aggiornare;
- "Totali": somma per fornitore, calcolata con formule dal foglio Hub;
- "Montaggio": come si usano distanziali, viti e rondelle del kit.

Il numero di sensori ESP sta nella cella B1 del foglio Hub: le quantità dei pezzi per sensore sono
formule che la moltiplicano. Prezzi vuoti = da preventivo o non ancora verificati.
"""

from __future__ import annotations

from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

HERE = Path(__file__).resolve().parent
OUT = HERE / "da-comprare.xlsx"

SENSORI = 1  # valore iniziale di Hub!B1, da cambiare nel foglio
N = "$B$1"   # riferimento usato nelle formule delle quantità

LCSC_NOTE = "Con il montaggio solo SMD i pezzi a foro passante non li monta JLCPCB: si saldano a mano."

# (fornitore, uso, pezzo, codice, qta, prezzo unitario EUR, link o file, note)
# qta è un numero o una formula con N; prezzo None = da preventivo / da verificare
RIGHE = [
    # --- JLCONE: un ordine unico per scheda montata e stampe 3D
    ("JLCONE", "Scheda", "PCB rev D, 5 pezzi, con montaggio dei soli SMD", "PCB + PCBA", 1, 78.96,
     "hardware/rev-d/fab/poderebot-io-revD.zip + jlcpcb/bom-smd.csv + jlcpcb/cpl-smd.csv",
     "PCB 1,83 + PCBA 77,13 (setup 47,12, stencil 15,13, componenti 2,53, bobine 11,35). U1 a rotazione 90/270 "
     "con il pallino sul pad quadrato."),
    ("JLCONE", "Case Raspberry", "Corpo, nylon SLS 3201PA-F", "tray.stl", 1, None,
     "hardware/rev-d/case/tray.stl", "Preventivo atteso 144,41 x 70,20 x 40,00 mm. Nessun supporto."),
    ("JLCONE", "Case Raspberry", "Coperchio, nylon SLS 3201PA-F", "lid.stl", 1, None,
     "hardware/rev-d/case/lid.stl", "Preventivo atteso 121,00 x 70,20 x 4,39 mm."),
    ("JLCONE", "Case ESP", "Corpo, nylon SLS 3201PA-F", "esp32-sensor-tray.stl", f"={N}", None,
     "hardware/sensore-esp32/esp32-sensor-tray.stl", "Uno per sensore. Preventivo atteso 61,5 x 50 x 19,1 mm."),
    ("JLCONE", "Case ESP", "Coperchio, nylon SLS 3201PA-F", "esp32-sensor-lid.stl", f"={N}", None,
     "hardware/sensore-esp32/esp32-sensor-lid.stl", "Uno per sensore. Preventivo atteso 60 x 40 x 2,8 mm."),
    ("JLCONE", "Spedizione", "Spedizione combinata PCBA + stampe", "", 1, None, "",
     "Il pacco parte quando è pronta la PCBA, la parte più lenta."),
    # --- LCSC: pezzi a foro passante da saldare a mano
    ("LCSC", "U1", "Driver 8 canali DMOS, DIP-18", "TBD62083APG (C114143)", 1, 1.83,
     "https://www.lcsc.com/product-detail/C114143.html", LCSC_NOTE),
    ("LCSC", "F1", "Polifusibile radiale 1,1 A", "MF-R110 (C208481)", 1, 0.15,
     "https://www.lcsc.com/product-detail/C208481.html", ""),
    ("LCSC", "C1", "Elettrolitico 470 uF 10 V, Ø6,3 x 11 mm, 105 °C", "10YXJ470M6.3X11 (C432359)", 1, 0.07,
     "https://www.lcsc.com/product-detail/C432359.html", ""),
    ("LCSC", "J2 J3 J4 J5 J8 J9", "Morsetto a vite 2 vie, passo 5,0 mm", "KF301-5.0-2P (C474881)", 6, 0.0938,
     "https://www.lcsc.com/product-detail/C474881.html", ""),
    ("LCSC", "J6, J7", "Morsetto a vite 3 vie, passo 5,0 mm", "KF301-5.0-3P (C474882)", 3, 0.1288,
     "https://www.lcsc.com/product-detail/C474882.html",
     "1 per J6 e 2 affiancati per J7: il 6 vie da 5,0 mm non esiste a catalogo."),
    # --- Cariati
    ("Cariati", "K1-K6", "Relè Finder serie 32, 1 NA 6 A, bobina 5 V", "32.21.7.005.4300", 6, 4.99,
     "https://www.cariatielettronica.eu/it/5v/7784-rele-322170054300-bobina-5v-dc-spst-6a-30vdc-250vac-4-pin-finder-finder-7427066581251.html",
     "Unico fornitore con disponibilità. Non è nel catalogo LCSC."),
    # --- Amazon
    ("Amazon", "J1", "Connettore femmina 2x20, passo 2,54, corpo 8,5 mm (confezione da 5)", "B0G1RWFBCJ", 1, 14.99,
     "https://www.amazon.it/dp/B0G1RWFBCJ", "Se ne usa 1. Deve avere il corpo da 8,5 mm."),
    ("Amazon", "J10 (facoltativo)", "Cavetti Dupont femmina-femmina 20 cm, 120 misti", "B08LMHNNH3", 0, None,
     "https://www.amazon.it/dp/B08LMHNNH3", "Solo se si usa J10 per un modulo relè esterno: metti 1 in Qta."),
    # --- Tecnomat Aprilia, ritiro in negozio
    ("Tecnomat", "Morsetti", "Puntalini (terminali a bussola) misti 0,5-2,5 mm², 400 pz", "25081087", 1, 6.90,
     "https://www.tecnomat.it/it/m-400-terminali-buss-suprema-0-5-2-5mm-25081087/",
     "Reparto elettricità, corsia 3. La misura più piccola è 0,5 mm²: per fili da 0,25 serve un altro assortimento."),
    ("Tecnomat", "Coperchio ESP", "Vite M2,5 x 8 in acciaio inox", "", f"=4*{N}", None,
     "https://www.amazon.it/dp/B08GJ9F65Q",
     "Da cercare in negozio: online Tecnomat non ha M2,5. Il link è il ripiego Amazon (20 pz). "
     "Servono in acciaio: quelle in nylon del kit non filettano la plastica."),
    ("Tecnomat", "Fori J7 e J10", "Passacavo in gomma per foro 8 mm, interno ~6 mm, flangia max 13 mm", "", 2, None,
     "https://www.amazon.it/dp/B0D9Y9NX7B",
     "Da cercare in negozio: online Tecnomat non li ha. Il link è il ripiego Amazon (44 pz)."),
    # --- già in casa: da non ricomprare, solo da controllare
    ("Già in casa", "Montaggio", "Kit distanziali nylon M2,5 (335 pz)", "", 1, 0,
     "", "Copre distanziali, viti x8 e rondelle di Raspberry ed ESP: vedi il foglio Montaggio."),
    ("Già in casa", "Puntalini", "Pinza crimpatrice TEENO con 6 ganasce", "B0CKR91XLQ", 1, 0,
     "https://www.amazon.it/dp/B0CKR91XLQ", "Usare la ganascia dei terminali tubolari."),
    ("Già in casa", "Bot", "Raspberry Pi 3 B+ con alimentatore e micro-SD", "", 1, 0, "", "Quello già in uso."),
    ("Già in casa", "Nodo ESP", "Modulo ESP32 52 x 28 mm con fori, USB-C", "", f"={N}", None, "",
     "Da verificare: primo pin a ≥ 7 mm dal bordo corto, USB-C montata sopra la scheda."),
    ("Già in casa", "Nodo ESP", "Sonda DS18B20 su cavo, 3 fili", "", f"={N}", None, "", "Da verificare."),
    ("Già in casa", "Nodo ESP", "Resistenza 4,7 kΩ (pull-up dati)", "", f"={N}", None, "", "Da verificare."),
    ("Già in casa", "Nodo ESP", "Alimentatore USB-C 5 V", "", f"={N}", None, "", "Da verificare."),
]

FORNITORI = ["JLCONE", "LCSC", "Cariati", "Amazon", "Tecnomat", "Già in casa"]

MONTAGGIO = [
    ("Raspberry, dal basso", "4 viti M2,5 x 8 dal fondo -> Pi -> 4 distanziali F-F x 10 -> 2 rondelle -> scheda "
     "-> 4 distanziali M-F 20+6 -> coperchio -> 4 viti M2,5 x 8"),
    ("Perché le rondelle", "Portano i 10 mm a 11: sotto gli 11 il 2x20 tocca l'header del Pi prima che la scheda "
     "appoggi e stringendo la scheda si piega. Due rondelle devono fare almeno 1 mm; fino a 1 mm in più va bene."),
    ("Perché x8 dal fondo", "La x12 entrerebbe 6,7 mm nella F-F da 10 e toccherebbe il maschio della M-F di sopra."),
    ("ESP, dentro", "4 distanziali F-F x 10 nelle sedi esagonali del fondo -> modulo -> 4 viti M2,5 x 8 con rondella."),
    ("ESP, coperchio", "4 viti M2,5 x 8 in acciaio nelle colonne del corpo: stringere piano."),
    ("ESP, ordine", "Saldare la sonda e passare il cavo con la scheda fuori dal case, poi distanziali, scheda, coperchio."),
]


def main() -> None:
    wb = Workbook()
    head_fill = PatternFill("solid", fgColor="D9E1F2")
    group_fill = PatternFill("solid", fgColor="E2EFDA")
    total_fill = PatternFill("solid", fgColor="FFF2CC")
    bold = Font(bold=True)
    wrap = Alignment(wrap_text=True, vertical="top")

    ws = wb.active
    ws.title = "Hub"
    ws["A1"] = "Sensori ESP"
    ws["B1"] = SENSORI
    ws["C1"] = "cambia questo numero: le quantità per sensore si aggiornano"
    ws["A1"].font = bold
    ws["B1"].fill = total_fill
    ws["B1"].font = bold

    cols = ["Fornitore", "Uso", "Pezzo", "Codice", "Qta", "Prezzo", "Totale", "Link o file", "Stato", "Note"]
    ws.append([])
    ws.append(cols)
    header_row = ws.max_row
    for c in range(1, len(cols) + 1):
        cell = ws.cell(row=header_row, column=c)
        cell.font = bold
        cell.fill = head_fill

    for fornitore in FORNITORI:
        ws.append([f"▸ {fornitore}"])  # diverso dal nome, così SUMIF e COUNTIFS di Totali non lo contano
        r = ws.max_row
        for c in range(1, len(cols) + 1):
            ws.cell(row=r, column=c).fill = group_fill
        ws.cell(row=r, column=1).font = bold
        for f, uso, pezzo, codice, qta, prezzo, link, note in RIGHE:
            if f != fornitore:
                continue
            ws.append([f, uso, pezzo, codice, qta, prezzo, None, link, "da ordinare" if f != "Già in casa" else "da controllare", note])
            r = ws.max_row
            if prezzo is not None:
                ws.cell(row=r, column=7).value = f"=E{r}*F{r}"
            if link.startswith("http"):
                ws.cell(row=r, column=8).hyperlink = link
            for c in (6, 7):
                ws.cell(row=r, column=c).number_format = "#,##0.00 €"
            for c in range(1, len(cols) + 1):
                ws.cell(row=r, column=c).alignment = wrap

    for i, w in enumerate([12, 18, 46, 24, 7, 10, 10, 52, 14, 70], start=1):
        ws.column_dimensions[get_column_letter(i)].width = w
    ws.freeze_panes = ws.cell(row=header_row + 1, column=1)
    last = ws.max_row
    ws.auto_filter.ref = f"A{header_row}:J{last}"

    tot = wb.create_sheet("Totali")
    tot.append(["Fornitore", "Totale noto", "Righe senza prezzo"])
    rng = f"Hub!$A${header_row + 1}:$A${last}"
    for f in FORNITORI:
        tot.append([
            f,
            f"=SUMIF({rng},A{tot.max_row + 1},Hub!$G${header_row + 1}:$G${last})",
            f'=COUNTIFS({rng},A{tot.max_row + 1},Hub!$F${header_row + 1}:$F${last},"")',
        ])
        tot.cell(row=tot.max_row, column=2).number_format = "#,##0.00 €"
    tot.append(["Totale", f"=SUM(B2:B{tot.max_row})", ""])
    tot.cell(row=tot.max_row, column=2).number_format = "#,##0.00 €"
    for c in range(1, 4):
        tot.cell(row=1, column=c).font = bold
        tot.cell(row=1, column=c).fill = head_fill
        tot.cell(row=tot.max_row, column=c).font = bold
        tot.cell(row=tot.max_row, column=c).fill = total_fill
    tot.append([])
    tot.append(["Le stampe 3D e le spedizioni non hanno prezzo: vanno lette sui preventivi."])
    tot.column_dimensions["A"].width = 16
    tot.column_dimensions["B"].width = 14
    tot.column_dimensions["C"].width = 20

    mont = wb.create_sheet("Montaggio")
    mont.append(["Cosa", "Come"])
    for cosa, come in MONTAGGIO:
        mont.append([cosa, come])
        mont.cell(row=mont.max_row, column=2).alignment = wrap
    for c in range(1, 3):
        mont.cell(row=1, column=c).font = bold
        mont.cell(row=1, column=c).fill = head_fill
    mont.column_dimensions["A"].width = 22
    mont.column_dimensions["B"].width = 110

    wb.save(OUT)
    print(f"scritto {OUT}")


if __name__ == "__main__":
    main()
