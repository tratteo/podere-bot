# BOM su TME

Fornitore: TME Italia (Grassobbio). Spedizione a peso, nessuna dogana, fattura italiana.

**Verificato** = pagina del prodotto aperta, prezzo e giacenza visti.
**Da confermare** = il componente è standard e TME lo tratta, ma il codice esatto va scelto dalla
scheda del fornitore: scrivo l'MPN e il criterio, non un URL inventato.

## Verificati

| Qta | Componente | Codice TME | Prezzo | Giacenza | URL |
|----:|------------|-----------|-------:|---------:|-----|
| 1 | ULN2803A, DIP-18, ST | ULN2803A | 1,76 € | 4.193 | https://www.tme.eu/it/details/uln2803a/drivers-integrated-circuits/stmicroelectronics |
| 4 | Morsetto Phoenix MKDS 1,5/2-5,08 | MKDS1.5/2-5.08 | 0,96 $ | 253 | https://www.tme.eu/it/details/mkds1.5_2-5.08/pcb-terminal-blocks/phoenix-contact/1715721 |
| 1 | Morsetto Phoenix MKDSN 1,5/2-5,08 (alternativa più economica) | MKDSN1.5/2-5.08 | 0,54 $ | 3.687 | https://www.tme.eu/it/details/mkdsn1.5_2-5.08/pcb-terminal-blocks/phoenix-contact/1729128 |
| 1 | TVS ESD 5 V, SOD-323 | PESD5V0S1BA.115 | 0,18 $ | **0**, prodotto difficile | https://www.tme.eu/it/details/pesd5v0s1ba.115/bidirectional-tvs-smd-diodes/nexperia/pesd5v0s1ba-115 |

La TVS è fuori stock: al suo posto va la **PESD5V0L1BA** (stessa famiglia, SOD-323, 500 W) oppure una
qualunque TVS bidirezionale da 5 V in SOD-323. Il footprint non cambia.

## Da confermare al momento dell'ordine

| Qta | Componente | MPN o criterio |
|----:|------------|----------------|
| 4 | Relè Finder 32.21, bobina 5 V, SPST-NO | famiglia `32.21` a catalogo TME, 8 varianti; serve quella con bobina 5 V DC e contatto normalmente aperto, corpo 20,9 × 10,6, piedini `A1 A2 11 14` |
| 1 | Morsetto 3 vie | stessa serie del 2 vie (`MKDS 1,5/3-5,08`), passo 5,08 |
| 1 | Morsetto 6 vie | `MKDS 1,5/6-5,08`, passo 5,08 |
| 6 | Resistenza 0805 10 kΩ 1% | valore standard, 0,125 W |
| 1 | Resistenza 0805 1 kΩ 1% | |
| 1 | Resistenza 0805 4,7 kΩ 1% | |
| 1 | Resistenza 0805 100 Ω 1% | |
| 2 | Condensatore 0805 100 nF 50 V X7R | |
| 1 | Condensatore 0805 10 µF 16 V X5R | |
| 1 | Elettrolitico 470 µF 10 V, passo 2,5 mm, diametro 6,3 | |
| 1 | LED 0805 rosso | |
| 1 | Poli-fusibile 1,1 A radiale | Bourns `MF-R110` o equivalente |
| 1 | Header 2×20 femmina 2,54 mm, altezza 11 mm | |

## Come chiuderla in dieci minuti

TME ha il **Quick Buy**: si incolla un elenco di codici e costruisce il carrello. Le righe qui sopra
sono già nell'ordine giusto per quello. Per i passivi il codice definitivo si legge dal `bom.csv`
esportato da KiCad una volta che ogni simbolo ha il campo `MPN` compilato: è il passo che manca, e a
quel punto ogni riga ha anche il suo link.
