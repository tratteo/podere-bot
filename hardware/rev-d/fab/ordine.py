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
    out.append("## Perché tre siti")
    out.append("")
    out.append("| Componente | LCSC | DigiKey | TME | Cariati |")
    out.append("|---|---|---|---|---|")
    out.append("| U1, TBD62083APG | **1.699 pezzi, 1,99 USD** | 6.504, 2,44 | non disponibile | non disponibile |")
    out.append("| K1-K6, Finder 32.21.7.005.4300 | non trattato | non trattato | 0 pezzi, 11 settimane | **10 pezzi, 4,99** |")
    out.append("| J1, connettore 2x20 femmina | solo maschi, niente 8,5 mm | **1.256 pezzi, 1,97** | assente | non disponibile |")
    out.append("| Morsetti 5,0 mm | **KF301, 37.595 pezzi, 0,10 USD** | non trattati | DEGSON esauriti | non trattati |")
    out.append("| Passivi | **UNI-ROYAL e YAGEO, milioni di pezzi** | solo sostituti | Yageo esatti, in stock | non trattati |")
    out.append("| C1, 470 uF Ø6,3 x 11 | **46.810 pezzi, 0,07 USD** | 114.164, 0,30 | 0 pezzi | non trattati |")
    out.append("| D6, TVS ESD 3,3 V SOD-323 | **61.480 pezzi, 0,03 USD** | 3,3 V solo marketplace | esaurito | non trattato |")
    out.append("| F1 e D5 | stessi MPN, in stock | in stock | in stock | non trattati |")
    out.append("")
    out.append(
        "LCSC copre tredici voci su quindici. Restano fuori solo i relè, che ha solo Cariati subito, e "
        "il connettore femmina 2x20: su LCSC ci sono solo pin header maschi, e un maschio al posto "
        "della femmina non entra sui pin del Raspberry. Da qui tre ordini invece di quattro."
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
        "ordine più circa 0,016 USD per punto di saldatura, secondo le loro pagine di aiuto) e lavora "
        "con il catalogo LCSC. Con questo piano **tredici voci su quindici sono già su LCSC**: "
        "U1, D6, C1, F1, D5, resistenze, condensatori e i morsetti KF301. Restano fuori i **sei relè "
        "Finder** e il **connettore 2x20 femmina**."
    )
    out.append("")
    out.append("| Strada | Cosa si monta da solo | Costo indicativo |")
    out.append("|---|---|---|")
    out.append("| JLCPCB monta LCSC, tu metti relè e connettore | 6 relè + 1 connettore 2x20 (46 punti) | 60-100 EUR per 5 schede, più i pezzi |")
    out.append("| PCBWay o assemblatore europeo turnkey | niente: comprano loro anche relè e connettore | da chiedere un preventivo, tipicamente 150-400 EUR per 1-5 schede |")
    out.append("| Tutto a mano | tutto | i 35 EUR di pezzi, più saldatore e tempo |")
    out.append("")
    out.append(
        "La via di mezzo è la prima: JLCPCB salda i 0805, il driver DIP-18, i morsetti e il fusibile; "
        "restano i relè e il connettore, tutti a passo largo."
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
