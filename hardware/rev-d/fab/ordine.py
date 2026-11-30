"""Genera il piano d'ordine della revisione D: un markdown leggibile e un foglio di calcolo da tenere
aggiornato mentre i pezzi arrivano.

La fonte e' `ordine.json`: prezzi e giacenze sono stati letti sui cataloghi il 30 novembre 2026, con
IVA esclusa su TME e DigiKey e IVA inclusa su Cariati. Lo stato di ogni riga (`da ordinare`, `ordinato`,
`ricevuto`) si cambia li' e si rilancia:

    python hardware/rev-d/fab/ordine.py

Scrive `ordine.md` e `ordine.xlsx` nella stessa cartella.
"""

from __future__ import annotations

import json
from collections import OrderedDict
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

HERE = Path(__file__).resolve().parent
DATA = HERE / "ordine.json"


def it(x: float, n: int = 2) -> str:
    return f"{x:.{n}f}".replace(".", ",")


def total(row: dict) -> float:
    return round(row["qta"] * row["prezzo"], 2)


def groups(rows: list[dict]) -> "OrderedDict[str, list[dict]]":
    out: OrderedDict[str, list[dict]] = OrderedDict()
    for row in rows:
        out.setdefault(row["gruppo"], []).append(row)
    return out


def plan_text(data: dict) -> list[str]:
    by_site = groups(data["righe"])
    lines = []
    for site, rows in by_site.items():
        lines.append(f"{site}: {len(rows)} righe, {it(sum(total(r) for r in rows))} EUR")
    return lines


def markdown(data: dict) -> str:
    by_site = groups(data["righe"])
    grand = sum(total(r) for r in data["righe"])
    out = []
    out.append(f"# Piano d'ordine, {data['revisione']} ({data['data']})")
    out.append("")
    out.append(
        "Pezzi, prezzi, giacenze e link letti direttamente sui cataloghi il 30 novembre 2026. "
        f"Totale dei componenti disponibili subito: **{it(grand)} EUR**. "
        + data["nota_iva"]
    )
    out.append("")
    out.append("## Perché quattro siti")
    out.append("")
    out.append("| Componente | TME | DigiKey | Farnell | RS | Cariati | LCSC |")
    out.append("|---|---|---|---|---|---|---|")
    out.append("| U1, TBD62083APG | non disponibile | **6.504 pezzi, 2,44** | 1.245 pezzi, 3,64 | non trattato | non disponibile | 1.702 pezzi, 2,06 USD |")
    out.append("| K1-K6, Finder 32.21.7.005.4300 | 0 pezzi, 11 settimane | non trattato | su ordinazione | 4,90 ma esaurito, 22 pezzi dal 4/12 | **10 pezzi, 4,99** | non trattato |")
    out.append("| J1, Sullins PPPC202LFBN-RC | non trattato | **1.256 pezzi, 1,97** | non trattato | solo equivalenti RS PRO | non disponibile | solo equivalenti da verificare |")
    out.append("| J10, Würth 61300311121 | non trattato | **196.341 pezzi, 0,12** | 96.500 pezzi | non verificato | non disponibile | equivalenti generici |")
    out.append("| C1, 470 uF 10 V Ø6,3 x 11 | **0 pezzi** | **114.164 pezzi, 0,30** | da verificare | non verificato | non trattato | 46.819 pezzi, 0,07 USD |")
    out.append("| D6, TVS ESD 3,3 V SOD-323 | esaurito | 3,3 V solo marketplace | solo bobina intera | esaurito | non trattato | **61.480 pezzi, 0,03 USD** |")
    out.append("| Passivi Yageo e Samsung | **tutti in stock, prezzi più bassi** | solo sostituti (RC0805FR non a catalogo) | da verificare | non verificati | solo generici | equivalenti |")
    out.append("")
    out.append(
        "Nessuno copre tutto: il driver non c'è su TME, il relè Finder è in stock solo da Cariati, i "
        "passivi ai codici esatti solo su TME, e il diodo TVS da 3,3 V è esaurito su TME, DigiKey, "
        "Farnell e RS (su DigiKey esiste solo in versione marketplace, 4.180 pezzi non spediti da loro). "
        "Da qui i quattro ordini."
    )
    out.append("")
    for site, rows in by_site.items():
        out.append(f"## {site}")
        out.append("")
        out.append("| Rif. | Componente | MPN | Qta | Prezzo | Totale | Pezzi disponibili | Stato | Link |")
        out.append("|---|---|---|---:|---:|---:|---:|---|---|")
        for r in rows:
            out.append(
                f"| {r['rif']} | {r['nome']} | `{r['mpn']}` | {r['qta']} | {it(r['prezzo'], 4)} | "
                f"{it(total(r))} | {r['disponibilita']} | {r['stato']} | [catalogo]({r['url']}) |"
            )
        out.append("")
        out.append(f"**Totale {site}: {it(sum(total(r) for r in rows))} EUR**")
        notes = [r for r in rows if r.get("note")]
        if notes:
            out.append("")
            for r in notes:
                out.append(f"- **{r['rif']}**: {r['note']}")
        out.append("")
    out.append("## Totale")
    out.append("")
    out.append("| Sito | Righe | Totale |")
    out.append("|---|---:|---:|")
    for site, rows in by_site.items():
        out.append(f"| {site} | {len(rows)} | {it(sum(total(r) for r in rows))} EUR |")
    out.append(f"| **Componenti** | **{len(data['righe'])}** | **{it(grand)} EUR** |")
    out.append("")
    out.append(
        "Spedizione: DigiKey è gratuita sopra i 75 EUR (visualizzato sul sito), RS sopra i 60 EUR "
        "(non usato in questo piano). TME e Cariati: costo da leggere al checkout, sopra i 30-40 EUR "
        "di solito resta sotto i 10 EUR."
    )
    out.append("")
    out.append("## Da completare a parte")
    out.append("")
    out.append("| Rif. | Componente | Perché | Cosa fare |")
    out.append("|---|---|---|---|")
    for e in data["esclusi"]:
        out.append(f"| {e['rif']} | {e['nome']} | {e['motivo']} | {e['dettaglio']} |")
    out.append("")
    out.append("Minuteria meccanica (distanziali, viti, passacavi, puntalini, cavo Dupont, tasselli): "
               "8 voci, da un negozio di ferramenta o dal reparto meccanico di TME, indicativamente "
               "15-25 EUR. Non entra nel totale qui sopra.")
    out.append("")
    out.append("## Alternative, se si vuole scendere a due siti")
    out.append("")
    out.append(
        "TME + Farnell: il driver e il relè si ordinano entrambi su Farnell (driver disponibile, relè "
        "su ordinazione senza data), i passivi su TME. Si risparmia un ordine, ma il relè non spedisce "
        "subito e servono sostituti per J1, J10 e il morsetto 6 vie."
    )
    out.append("")
    out.append("## Scheda assemblata: cosa è possibile")
    out.append("")
    out.append(
        "JLCPCB monta anche i componenti a foro passante (manodopera intorno a 3,58-7,88 USD per "
        "ordine più circa 0,016 USD per punto di saldatura, secondo le loro pagine di aiuto), ma solo "
        "con pezzi del loro catalogo LCSC. Nel nostro caso ci sono U1, i passivi, il fusibile, il LED "
        "e C1. **Non ci sono**: i sei relè Finder, i sette morsetti DEGSON e il connettore 2x20 "
        "Sullins. Quindi una scheda completamente montata da JLCPCB con i pezzi esatti non è possibile."
    )
    out.append("")
    out.append("| Strada | Cosa si monta da solo | Costo indicativo |")
    out.append("|---|---|---|")
    out.append("| JLCPCB assieme a SMD e driver | 6 relè, 7 morsetti, connettore 2x20, fusibile, elettrolitico | 60-100 EUR per 5 schede, più i pezzi |")
    out.append("| PCBWay o un assemblatore europeo turnkey | niente: comprano loro i pezzi e saldano tutto | da chiedere un preventivo, per 1-5 schede tipicamente 150-400 EUR |")
    out.append("| Tutto a mano | tutto | i 38 EUR di pezzi, più saldatore e tempo |")
    out.append("")
    out.append(
        "La via di mezzo con meno rischio è la prima: i pezzi che restano da saldare sono grandi, "
        "hanno piazzole generose e non c'è nessun componente a 0,5 mm da centrare. Il driver DIP-18, "
        "che è l'unico con i piedini ravvicinati, lo monta JLCPCB."
    )
    out.append("")
    out.append("## Come si tiene aggiornato")
    out.append("")
    out.append(
        "Lo stato di ogni riga sta in `ordine.json` (`da ordinare`, `ordinato`, `ricevuto`). Si cambia "
        "li' e si rilancia `python hardware/rev-d/fab/ordine.py`: `ordine.md` e `ordine.xlsx` si "
        "rigenerano insieme."
    )
    out.append("")
    return "\n".join(out)


def spreadsheet(data: dict, path: Path) -> None:
    wb = Workbook()
    bold = Font(bold=True)
    head_fill = PatternFill("solid", fgColor="D9E1F2")
    total_fill = PatternFill("solid", fgColor="FFF2CC")

    ws = wb.active
    ws.title = "Piano"
    cols = ["Sito", "Rif.", "Componente", "MPN", "Qta", "Prezzo unit.", "Totale", "Pezzi disponibili", "Stato", "Link", "Note"]
    ws.append(cols)
    by_site = groups(data["righe"])
    row = 2
    for site, rows in by_site.items():
        for r in rows:
            ws.append([site, r["rif"], r["nome"], r["mpn"], r["qta"], r["prezzo"], total(r),
                       r["disponibilita"], r["stato"], r["url"], r.get("note", "")])
            ws.cell(row=row, column=10).hyperlink = r["url"]
            row += 1
        ws.append([site, "", f"Totale {site}", "", "", "", round(sum(total(r) for r in rows), 2), "", "", "", ""])
        for c in range(1, len(cols) + 1):
            ws.cell(row=row, column=c).fill = total_fill
            ws.cell(row=row, column=c).font = bold
        row += 1

    for c in range(1, len(cols) + 1):
        cell = ws.cell(row=1, column=c)
        cell.font = bold
        cell.fill = head_fill
        cell.alignment = Alignment(vertical="center", wrap_text=True)
    widths = [12, 18, 38, 26, 6, 12, 10, 16, 14, 70, 60]
    for i, w in enumerate(widths, start=1):
        ws.column_dimensions[get_column_letter(i)].width = w
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = f"A1:K{row - 1}"

    summary = wb.create_sheet("Riepilogo")
    summary.append(["Sito", "Righe", "Totale EUR"])
    for site, rows in by_site.items():
        summary.append([site, len(rows), round(sum(total(r) for r in rows), 2)])
    summary.append(["Totale componenti", len(data["righe"]), round(sum(total(r) for r in data["righe"]), 2)])
    for c in range(1, 4):
        summary.cell(row=1, column=c).font = bold
        summary.cell(row=1, column=c).fill = head_fill
    for c in range(1, 4):
        summary.cell(row=summary.max_row, column=c).font = bold
        summary.cell(row=summary.max_row, column=c).fill = total_fill
    summary.column_dimensions["A"].width = 24
    summary.column_dimensions["B"].width = 8
    summary.column_dimensions["C"].width = 14

    extra = wb.create_sheet("Da completare")
    extra.append(["Rif.", "Componente", "Qta", "Motivo", "Dettaglio"])
    for e in data["esclusi"]:
        extra.append([e["rif"], e["nome"], e["qta"], e["motivo"], e["dettaglio"]])
    extra.append(["", "Minuteria meccanica (8 voci)", "", "fuori dai cataloghi in linea",
                  "Distanziali, viti, passacavi, puntalini, cavo Dupont, tasselli: 15-25 EUR indicativi"])
    for c in range(1, 6):
        extra.cell(row=1, column=c).font = bold
        extra.cell(row=1, column=c).fill = head_fill
    for col, w in zip("ABCDE", [10, 46, 6, 40, 90]):
        extra.column_dimensions[col].width = w
    for r in extra.iter_rows(min_row=2):
        for cell in r:
            cell.alignment = Alignment(wrap_text=True, vertical="top")

    wb.save(path)


def main() -> None:
    data = json.loads(DATA.read_text(encoding="utf-8"))
    (HERE / "ordine.md").write_text(markdown(data), encoding="utf-8")
    spreadsheet(data, HERE / "ordine.xlsx")
    print("\n".join(plan_text(data)))
    print(f"totale {sum(total(r) for r in data['righe']):.2f} EUR")


if __name__ == "__main__":
    main()
