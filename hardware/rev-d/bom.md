# BOM, revisione D

La fonte di verità sono i campi `MPN`, `Manufacturer` e `BOM Comments` dei simboli nello schema,
scritti da `kicad/mpn.json`. `bom.csv` è l'export (`scripts/build.ps1 -Bom`). Questa pagina aggiunge
quello che lo schema non sa: perché ogni pezzo è quello, cosa è stato verificato sul datasheet e la
minuteria.

Fornitore preferito: TME. Prezzi e giacenza si leggono al momento dell'ordine; qui non ce ne sono.

**Verificato sul datasheet** = parametri letti nel documento del produttore, non ricordati.

## Componenti della scheda, quantità per una scheda

| Rif. | Qtà | Componente | MPN | Verifica |
|------|----:|------------|-----|----------|
| U1 | 1 | Driver 8 canali DMOS, DIP-18, pin-compatibile ULN2803A | Toshiba `TBD62083APG` | datasheet: R_on max 3,25 Ω, ingresso acceso a 2,5 V max, diodi di ricircolo verso COMMON |
| K1-K6 | 6 | Relè 1 NA 6 A, bobina 5 V sensibile | Finder `32.21.7.005.4300` | datasheet serie 32 (XII-2025): bobina 5 V codice 7.005, 125 Ω, 40 mA, aggancio 3,9 V, max 7,5 V; 1 NA 6 A / 250 V AC, 1500 VA in AC1; **AgSnO2**, carico minimo 10 V / 5 mA (500 mW); isolamento bobina-contatti 6 kV; corpo 20,9 × 10,6 mm, 10,7 mm sopra la scheda |
| F1 | 1 | Polifusibile radiale 1,1 A | Bourns `MF-R110` | 30 V, 1,1 A hold, 2,2 A trip, 0,10-0,18 Ω, passo 5,1 mm |
| D6 | 1 | Diodo ESD bidirezionale 3,3 V, SOD-323 | Nexperia `PESD3V3L1BA,115` | V_RWM 3,3 V, 101 pF tipici, 30 kV IEC 61000-4-2 |
| J2-J5, J8, J9 | 6 | Morsetto a vite 2 vie, passo **5,0 mm** | DEGSON `DG301-5.0-02P-12-00A(H)` | 17,5 A, 250 V, 1,5 mm², passo 5,0 |
| J6 | 1 | Morsetto a vite 3 vie, passo 5,0 mm | DEGSON `DG301-5.0-03P-12-00A(H)` | come sopra |
| J7 | 1 | Morsetto a vite 6 vie, passo 5,0 mm | DEGSON `DG301-5.0-06P-12-00A(H)` | come sopra |
| J10 | 1 | Strip 1×3 passo 2,54, THT, per cavetti Dupont | Wurth `61300311121` (codice da confermare) | nessun datasheet letto: va bene qualunque strip 1×3 con pin da 0,64 mm e corpo sotto i 3 mm |
| J1 | 1 | Connettore femmina 2×20, passo 2,54, THT dritto, **corpo alto 8,5 mm**, contatti dorati | Sullins `PPPC202LFBN-RC` o equivalente | altezza 8,5 mm da confermare sulla pagina; niente "round machined", "stacking", "extra tall", "11 mm" |
| R1-R8 | 8 | Resistenza 0805 10 kΩ 1% | Yageo `RC0805FR-0710KL` | pull-down degli ingressi del driver, uno per canale; **montate sul lato inferiore**, sotto U1 |
| R9 | 1 | Resistenza 0805 100 Ω 1% | Yageo `RC0805FR-07100RL` | serie su `SIG` verso J10. **Non montata di default** (DNP): solo se si usa J10 (nel podere, caldaia in modalità C), con modulo attivo alto. Nella `fab/bom.csv` ha una riga sua marcata `DNP`, separata da R13 |
| R11 | 1 | Resistenza 0805 1 kΩ 1% | Yageo `RC0805FR-071KL` | LED di presenza |
| R12 | 1 | Resistenza 0805 4,7 kΩ 1% | Yageo `RC0805FR-074K7L` | pull-up 1-Wire |
| R13 | 1 | Resistenza 0805 100 Ω 1% | Yageo `RC0805FR-07100RL` | serie sul data 1-Wire |
| C2 | 1 | Condensatore 0805 10 µF 16 V X5R | Samsung `CL21A106KOQNNNE` | |
| C3, C4 | 2 | Condensatore 0805 100 nF 50 V X7R | Samsung `CL21B104KBCNNNC` | |
| C1 | 1 | Elettrolitico 470 µF 10 V (o 16 V), radiale Ø 6,3, passo 2,5, 105 °C, alto al massimo 12 mm | da scegliere | criterio nello schema |
| D5 | 1 | LED rosso 0805 | Kingbright `KP-2012SURCK` | |

Le resistenze e i condensatori ceramici sono codici di serie: qualunque equivalente con lo stesso
valore, package e tensione va bene.

## Cosa non comprare

- **ULN2803A**: è il simbolo dello schema, non il componente. Cade 0,9-1,1 V e ai relè arriverebbero
  circa 3,7-3,8 V contro i 3,9 V di aggancio del 32.21: ADR-014 resta valida, e con il relè nuovo il
  margine è ancora più stretto che con il 34.51.
- **Finder 34.51.7.005.5010**: è il relè della revisione B. Costa 8,7 € invece di 4,5 e costringe a
  quattro strati e a una scheda piena; se torna la necessità dei contatti dorati (carico minimo
  50 mW), è la strada da riprendere.
- **Phoenix MKDS ...-5,08**: passo 5,08 mm, il footprint è a 5,0.
- **PESD5V0S1BA**: era la TVS da 5 V della prima stesura; la linea 1-Wire è a 3,3 V.

## Minuteria e montaggio

| Qtà | Pezzo | Dove va |
|----:|-------|---------|
| 4 | Distanziale M2,5 femmina-femmina, 11 mm | fra Raspberry e scheda |
| 4 | Distanziale M2,5 maschio-femmina, **20 mm**, maschio da almeno 5 mm | sopra la scheda, regge il coperchio (15 mm nella rev C: con 20 ci sta un Dupont su J10) |
| 4 | Vite M2,5 × 10 (non DIN 912) | dal fondo del case, attraverso il Pi, nei distanziali da 11 |
| 4 | Vite M2,5 × 6 | dal coperchio nei distanziali da 20 |
| 2 | Passacavo in gomma per foro da 8 mm | cavo di J7 e cavetto di J10 (lato sinistro del case) |
| 2 | Tasselli e viti da 4 mm | alette di fissaggio a muro |
| 1 conf. | Puntalini isolati per 0,25-0,5 mm² | estremità dei fili nei morsetti J2-J9 |
| 20 cm | Filo isolato 0,5 mm² | solo modalità B: ponticelli J7.1 → J5.2 e J5.1 → J7.5 |

Il cavo di J6 esce dal bordo destro del case insieme a quelli di J8 e J9: non serve il
passacavo da 8 mm per J6, che nella rev B stava sul fronte.

## Per la caldaia, secondo la modalità scelta

| Modalità | Cosa serve |
|---|---|
| A, OpenTherm | niente: i due fili su J5 |
| B, scatola a muro | 1 relè d'interfaccia da guida DIN con bobina **5 V DC**, 1 contatto 6 A 250 V AC, isolamento rinforzato bobina-contatto, LED e diodo integrati (Finder serie 38.51 o 34.51 su zoccolo) |
| C, modulo esterno | 1 modulo relè 5 V a un canale con optoaccoppiatore, morsetto a vite per il contatto, ingresso compatibile con 3,3 V; 1 cavetto Dupont femmina-femmina a 3 fili, 20 cm |

In modalità B il potere di interruzione in continua a 260 V del relè scelto va confrontato con la
corrente del termostato: la misura la fa l'elettricista.

## Misure fatte

| Circuito | Misura | Conseguenza |
|----------|--------|-------------|
| Ingressi dei cancelli | 14 V in alternata | dentro la bassa tensione; col 32.21 il minimo dichiarato è 10 V / 5 mA, la corrente resta da misurare (ADR-016) |
| Termostato caldaia, X2M 5-6 | 260 V in continua, 0 V in alternata | non va sulla scheda: modalità A, B o C (ADR-006) |
| Cavo caldaia | doppino, circa 30 m | dentro i 50 m ammessi da OpenTherm |
| Bobine dei relè | 6 × 40 mA a 5 V | 240 mA di regime, 333 mA con il modulo esterno: sotto gli 1,1 A di F1 |
| Tensione alla bobina | 4,75 − 0,04 (F1) − 0,13 (driver) = 4,58 V | 0,68 V sopra i 3,9 V di aggancio |
