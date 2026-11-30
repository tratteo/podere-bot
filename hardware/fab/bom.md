# BOM

La fonte di verità sono i campi `MPN`, `Manufacturer` e `BOM Comments` dei simboli nello schema
(scritti da `kicad/mpn.json`). `bom.csv` è l'export, rigenerato con la skill `bom` (vedi
`kicad/README.md`). Questa pagina aggiunge quello che lo schema non sa: perché ogni pezzo è quello,
cosa è stato verificato e la minuteria che non ha simbolo.

Fornitore preferito: TME. I prezzi e la giacenza vanno letti al momento dell'ordine: il sito TME non
si lascia leggere da script, quindi qui non ci sono prezzi.

**Verificato sul datasheet** = parametri letti dal documento del produttore (copia in
`hardware/datasheets/`, non versionata) o dalla sua pagina ufficiale.

## Componenti della scheda, quantità per una scheda

| Rif. | Qtà | Componente | MPN | Verifica |
|------|----:|------------|-----|----------|
| U1 | 1 | Driver 8 canali DMOS, DIP-18, pin-compatibile ULN2803A | Toshiba `TBD62083APG` | datasheet: R_on max 3,25 Ω, ingresso acceso a 2,5 V max, diodi di ricircolo verso COMMON |
| K1-K4 | 4 | Relè 1 NO 6 A, bobina 5 V sensibile | Finder `32.21.7.005.4300` | datasheet (XII-2025): 125 Ω, 40 mA, aggancio 3,9 V, max 7,5 V, carico minimo 10 V / 5 mA |
| F1 | 1 | Polifusibile radiale 1,1 A | Bourns `MF-R110` | 30 V, 1,1 A hold, 2,2 A trip, 0,10-0,18 Ω, passo 5,1 mm |
| D6 | 1 | Diodo ESD bidirezionale 3,3 V, SOD-323 | Nexperia `PESD3V3L1BA,115` | V_RWM 3,3 V, 101 pF tipici, 30 kV IEC 61000-4-2 |
| J2-J5 | 4 | Morsetto a vite 2 vie, passo **5,0 mm** | DEGSON `DG301-5.0-02P-12-00A(H)` | 17,5 A, 250 V, 1,5 mm², passo 5,0 |
| J6 | 1 | Morsetto a vite 3 vie, passo 5,0 mm | DEGSON `DG301-5.0-03P-12-00A(H)` | come sopra; TME lo tiene anche in variante `-00Z(H)`, stessa meccanica |
| J7 | 1 | Morsetto a vite 6 vie, passo 5,0 mm | DEGSON `DG301-5.0-06P-12-00A(H)` | come sopra, codice da confermare su TME |
| J1 | 1 | Connettore femmina 2×20, passo 2,54, THT dritto, **corpo alto 8,5 mm** | da scegliere | criterio nello schema; quello "da 11 mm" sbaglia l'altezza dello stack |
| R1-R6 | 6 | Resistenza 0805 10 kΩ 1% | Yageo `RC0805FR-0710KL` | |
| R11 | 1 | Resistenza 0805 1 kΩ 1% | Yageo `RC0805FR-071KL` | |
| R12 | 1 | Resistenza 0805 4,7 kΩ 1% | Yageo `RC0805FR-074K7L` | |
| R13 | 1 | Resistenza 0805 100 Ω 1% | Yageo `RC0805FR-07100RL` | |
| C2 | 1 | Condensatore 0805 10 µF 16 V X5R | Samsung `CL21A106KOQNNNE` | |
| C3, C4 | 2 | Condensatore 0805 100 nF 50 V X7R | Samsung `CL21B104KBCNNNC` | |
| C1 | 1 | Elettrolitico 470 µF 10 V (o 16 V), radiale Ø 6,3, passo 2,5, 105 °C, alto al massimo 12 mm | da scegliere | criterio nello schema |
| D5 | 1 | LED rosso 0805 | Kingbright `KP-2012SURCK` | |

Le resistenze e i condensatori ceramici sono codici di serie: qualunque equivalente con lo stesso
valore, package e tensione va bene.

## Cosa non comprare

- **ULN2803A**: è il simbolo dello schema, non il componente da montare. Cade 0,9-1,1 V (datasheet
  ST, 100 mA) e ai relè arriverebbero circa 3,9-4,1 V contro i 3,9 V di aggancio. ADR-014.
- **Phoenix MKDS ...-5,08**: passo 5,08 mm, il footprint è a 5,0. Sul 6 vie i piedini esterni
  finirebbero 0,2 mm fuori asse ciascuno.
- **PESD5V0S1BA**: era la TVS da 5 V della prima stesura; la linea 1-Wire è a 3,3 V.
- **Finder 32.21.7.005.2300**: codice della vecchia serie, il catalogo attuale ha solo `.4300`
  (contatto AgSnO2).

## Minuteria e montaggio

| Qtà | Pezzo | Dove va |
|----:|-------|---------|
| 4 | Distanziale M2,5 femmina-femmina, 11 mm, ottone o nylon | fra Raspberry e scheda |
| 4 | Distanziale M2,5 maschio-femmina, 15 mm, maschio da almeno 5 mm | sopra la scheda, regge il coperchio |
| 4 | Vite M2,5 × 10, testa cilindrica | dal fondo del case, attraverso il Pi, nei distanziali da 11 |
| 4 | Vite M2,5 × 6, testa cilindrica | dal coperchio nei distanziali da 15 |
| 2 | Passacavo in gomma per foro da 8 mm | cavo della sonda (lato frontale) e cavo di comando J7 (lato sinistro) |
| 2 | Tasselli e viti da 4 mm | alette di fissaggio a muro |

## Prima di ordinare

1. Misurare la tensione sui fili del termostato della caldaia: deve essere bassa tensione (≤ 24 V).
   La scheda non è isolata per il 230 V (ADR-006).
2. Misurare la corrente che passa nei contatti dei cancelli e della caldaia (tester in mA al posto del
   relè, contatto chiuso). Il Finder chiede almeno 10 V e 5 mA per un contatto affidabile nel tempo;
   sotto, il relè funziona ma i contatti possono ossidarsi in qualche anno (ADR-016).
