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
| J1 | 1 | Connettore femmina 2×20, passo 2,54, THT dritto, **corpo alto 8,5 mm**, contatti dorati per pin quadri da 0,64 mm | Sullins `PPPC202LFBN-RC` o equivalente | altezza 8,5 mm da confermare sulla pagina; niente "round machined", "stacking", "extra tall", "11 mm" |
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
| 4 | Vite M2,5 × 10, testa bombata ISO 7380 o testa bassa DIN 7985 (**non** DIN 912) | dal fondo del case, attraverso il Pi, nei distanziali da 11; la sede è Ø 5,5 × 2 mm |
| 4 | Vite M2,5 × 6, qualsiasi testa | dal coperchio nei distanziali da 15 |
| 2 | Passacavo in gomma per foro da 8 mm | cavo della sonda (lato frontale) e cavo di comando J7 (lato sinistro) |
| 2 | Tasselli e viti da 4 mm | alette di fissaggio a muro |
| 1 conf. | Puntalini isolati per 0,25-0,5 mm² e qualche puntalino doppio | estremità dei fili nei morsetti J2-J7 |
| 20 cm | Filo isolato 0,5 mm² | solo variante B: ponticelli J7.1 → J5.2 e J5.1 → J7.5 |

## Scatola a muro, parte caldaia (solo variante B)

Serve solo se la caldaia non accetta il comando sui morsetti OpenTherm X1M 3-4 e resta su X2M 5-6 a
260 V in continua (ADR-006). In quel caso il relè sta nella scatola a muro, che la collega e
certifica l'elettricista, e va installata prima o insieme alla scheda.

| Qtà | Pezzo | Criterio |
|----:|-------|----------|
| 1 | Relè d'interfaccia da guida DIN | bobina **5 V DC**, 1 contatto 6 A 250 V AC, isolamento rinforzato bobina-contatto, LED e diodo integrati (Finder serie 38.51 o 34.51 su zoccolo con modulo, codice da confermare sul catalogo) |
| 1 | Passacavo per i fili della caldaia | separato da quello del cavo a 5 V |

Il potere di interruzione in continua a 260 V del relè scelto va confrontato con la corrente del
termostato: la misura l'elettricista.

## Misure fatte

| Circuito | Misura | Conseguenza |
|----------|--------|-------------|
| Ingressi dei cancelli | 14 V in alternata | dentro la bassa tensione, sopra i 10 V minimi del relè; corrente ancora da misurare (ADR-016) |
| Termostato caldaia, X2M 5-6 | 260 V in continua, 0 V in alternata | non va sulla scheda: prova su X1M 3-4 (variante A) o relè nella scatola a muro (variante B), ADR-006 |
| Cavo caldaia | doppino, circa 30 m | dentro i 50 m ammessi da OpenTherm |
