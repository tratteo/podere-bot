# BOM, stato della verifica

Fornitore scelto: **TME** (TME Italia S.r.l., Grassobbio). Spedizione a peso, nessuna dogana,
fattura italiana.

Stato: **verificato** = ho aperto la pagina del prodotto e ho visto prezzo e giacenza.
**da verificare** = il componente è standard e TME lo tratta, ma il codice esatto va confermato al
momento dell'ordine.

## Verificati

| Qta | Componente | Codice TME | Prezzo | Giacenza | URL |
|----:|------------|-----------|-------:|---------:|-----|
| 1 | ULN2803A, DIP-18, ST | ULN2803A | 1,76 € | 4.193 | https://www.tme.eu/it/details/uln2803a/drivers-integrated-circuits/stmicroelectronics |
| 4 | Morsetto Phoenix MKDS 1,5/2-5,08 | MKDS1.5/2-5.08 | 0,96 $ | 253 | https://www.tme.eu/it/details/mkds1.5_2-5.08/pcb-terminal-blocks/phoenix-contact/1715721 |
| 1 | Header 2×20 femmina 2,54 (da confermare il codice) | da cercare | | | |

## Da verificare

| Qta | Componente | Note |
|----:|------------|------|
| 4 | Relè Finder 32.21, bobina 5 V, SPST-NO | la famiglia 32.21 è a catalogo TME e il footprint KiCad è la variante x300 (20,9 × 10,6 mm, 4 piedini); il codice d'ordine esatto con bobina 5 V va scelto dalla scheda TME |
| 1 | Morsetto Phoenix MKDS 1,5/3-5,08 | sonda, 3 vie |
| 1 | Morsetto Phoenix MKDS 1,5/6-5,08 | comando luci, 6 vie |
| 6 | Resistenza 0805 10 kΩ | pull-down |
| 1 | Resistenza 0805 1 kΩ | LED di presenza |
| 1 | Resistenza 0805 4,7 kΩ | pull-up 1-Wire |
| 1 | Resistenza 0805 100 Ω | serie 1-Wire |
| 2 | Condensatore 0805 100 nF | disaccoppiamento |
| 1 | Condensatore 0805 10 µF | disaccoppiamento |
| 1 | Elettrolitico 470 µF 10 V, passo 2,5 mm | bulk sul 5 V |
| 1 | LED 0805 | presenza alimentazione |
| 1 | TVS ESD 5 V, SOD-323 | protezione 1-Wire |
| 1 | Poli-fusibile 1,1 A | Bourns MF-R110 o equivalente radiale |

## Cosa manca per chiudere l'ordine

I codici dei passivi si generano dal file `bom.csv` esportato da KiCad quando i simboli hanno il
campo MPN compilato: è il passo successivo, e a quel punto ogni riga ha il link.
