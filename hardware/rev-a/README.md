# PodereBot IO, revisione A

Prima revisione della scheda HAT per il Raspberry Pi 3 B+: quattro relè Finder 32.21 su un driver
TBD62083APG, sonda 1-Wire, cavo di comando verso la scatola a muro. **Superata**: la revisione da
ordinare è la D (`hardware/rev-d`). Resta qui per la storia del progetto e per confronto.

Fino al 30 novembre 2026 questi file stavano direttamente in `hardware/` (`hardware/kicad`,
`hardware/fab`, `hardware/case`, `hardware/scripts`, più alcuni documenti in `hardware/docs`). I
README delle revisioni B e C citano ancora quei percorsi: oggi sono le cartelle qui sotto.

| Cartella o file | Contenuto |
|---|---|
| `kicad/` | progetto KiCad 10, `generate.py` (schema), `layout.py` e `route.py` (PCB), `mpn.json` |
| `fab/` | BOM, Gerber, drill, CPL, zip per JLCPCB, note di fabbricazione |
| `case/` | `case.scad` e i suoi export |
| `scripts/` | `build.ps1` (ERC, DRC, SVG, Gerber, STEP, BOM) e `netlist_table.py` |
| `diagrams/` | SVG dello schema e del PCB generati da `build.ps1 -Svg` |
| `pinout.md` | mappa dei pin della rev A |
| `netlist.md` | net per net, i piedini collegati |
| `power-budget.md` | correnti, dissipazioni, sezioni delle piste della rev A |
| `assembly-and-test.md` | ordine di saldatura e collaudo della rev A |

```powershell
$py = 'C:\Users\matteo\AppData\Local\Programs\KiCad\10.0\bin\python.exe'
& $py hardware\rev-a\kicad\layout.py
& $py hardware\rev-a\kicad\route.py
pwsh hardware/rev-a/scripts/build.ps1 -All
```
