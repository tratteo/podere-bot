# Case della revisione D

`case.scad` è il case della revisione C con tre correzioni:

- **11,5 mm in più a sinistra.** Nella rev C fra la faccia di J7 e la parete restavano 2,7 mm, e sei
  fili con il puntalino (colletto di 5-6 mm) non riuscivano a piegare verso il foro. Ora sono 14 mm
  (`play_left = 14`).
- **Coperchio 5 mm più alto.** Un connettore Dupont infilato su J10 arriva a circa 16,5 mm sopra la
  scheda; con i distanziali da 15 mm il coperchio non chiudeva. Ora i distanziali alti sono da
  **20 mm** e restano 3,5 mm per la piega del cavetto.
- **Colonna destra dei morsetti girata.** J6, J8 e J9 hanno ora l'ingresso dei fili verso la parete
  destra, dove c'è la feritoia sopra le prese USB; la feritoia copre y 6,5..48 della scheda.

## Correzioni dopo la validazione

- **Feritoie di dietro sopra la scheda.** Erano fra Pi e scheda (z 9,1..17,1), ma su quel lato il
  volume sopra il processore è chiuso: il 2x20 (scheda x 21,56..73,45) sta a 2,6 mm dalla parete e i
  due distanziali di dietro (x 18,5 e 76,5) chiudono i due capi, quindi 7 feritoie su 8 vedevano solo
  la plastica del connettore. Il volume fra Pi e scheda è aperto solo a sinistra, sul fronte e a
  destra: l'aria scaldata dal processore esce da lì, sale lungo i bordi della scheda e si raccoglie
  sotto il coperchio. Le 8 feritoie ora stanno sopra il piano della scheda, da z 21,2 a 31,2, dove
  sfogano quell'aria insieme a quella delle bobine dei relè.
- **Feritoie d'ingresso al posto dello sportello della micro-SD.** Lo sportello era a 29 mm dal bordo
  del Pi: non ci si arrivava. Al suo posto ci sono 4 feritoie 3 × 10 mm in basso (z 6..16) sulla
  parete sinistra, davanti all'unico lato del volume fra Pi e scheda libero da prese e spine: l'aria
  fresca entra qui, passa sopra il processore ed esce dalle feritoie di dietro e del coperchio. La
  micro-SD si cambia aprendo il case.
- **Foro di J10 più alto e sotto il labbro.** Il connettore Dupont su J10 arriva a z 36,7; con il
  foro centrato a z 25,2 il cavetto doveva fare un giro a U in 3,5 mm. Ora il foro va da z 27,5 a
  35,5: il cavetto esce in alto dal Dupont, piega di 90 gradi e in 17 mm scende di circa 5 mm fino al
  foro, e la flangia del passacavo (Ø11-13) resta sotto il labbro del coperchio (z 38,2).
- **Pilastrino sotto la sporgenza sinistra.** La scheda sporge di 18,5 mm a sinistra dei distanziali,
  con J7 sul bordo, e stringendo le viti dei morsetti si flette. Il pilastrino Ø5 va dal fondo al
  piano inferiore della scheda (z 18,6) in scheda x 8,5, y 28. Il punto chiesto, x 9, y 23, non era
  libero: ci passa sopra `/OC2` su F.Cu a 0,2 mm. x 8,5, y 28 è il punto libero più vicino (piste su
  F.Cu e B.Cu, via e pad tutti a più di 3 mm dal centro, il più vicino `/GPIO18` a 3,06 mm) e sta a
  metà fra i due distanziali di sinistra (y 3,5 e 52,5).
- **Angoli interni raggiati.** Con il vano a spigolo vivo e l'esterno raggiato di 3 mm la parete agli
  angoli scendeva a 1,59 mm; con un raggio interno di 1 mm, concentrico, torna a 2,0. Il labbro del
  coperchio ha gli angoli esterni raggiati di 0,6 mm, concentrico con il vano, così il gioco resta
  0,4 mm anche agli angoli; per il resto il labbro è invariato.
- **Appoggi del Pi Ø6** invece di Ø7, la piazzola libera attorno ai fori del Pi; foro vite Ø2,8.
- **Segno di verso sul coperchio.** Tre frecce verso il lato dei morsetti J2-J5, incise 0,6 mm sulla
  faccia esterna: in rilievo non si potrebbe stampare, perché quella faccia sta sul piatto. La
  scritta `FRONTE` è stata tolta: fra le lettere restavano lamelle di nylon da 0,1-0,7 mm, che
  JLC3DP segnala come pareti sotto 0,8 mm.
- **Sede delle teste dal fondo 2,0 mm.** Con 2,3 il bordo della sede (Ø5,5) restava a 0,74 mm dal
  pavimento fuori dall'appoggio Ø6, sotto la soglia di 0,8 di JLC3DP; con 2,0 sono 1,03 mm, e la
  testa a croce ISO 7045 M2,5 del kit (Ø5,0 × 1,75) resta comunque dentro.

Il montaggio:

```
4 viti M2,5 x 10 dal fondo -> Pi -> 4 distanziali F-F da 11 mm -> scheda
-> 4 distanziali M-F da 20 mm -> coperchio -> 4 viti M2,5 x 6
```

Con il kit di distanziali in nylon M2,5 (F-F 6/10/15/20, M-F 6+6..20+6, viti 8/12/20), che non ha
la F-F da 11 né le viti da 6 e da 10:

```
4 viti M2,5 x 8 dal fondo -> Pi -> 4 distanziali F-F da 10 -> 2 rondelle da 0,5 -> scheda
-> 4 distanziali M-F 20+6 -> coperchio -> 4 viti M2,5 x 8
```

Le due rondelle portano i 10 mm a 11: con meno, il 2x20 tocca il fondo dell'header del Pi prima
che la scheda appoggi sui distanziali, e stringendo la scheda si piega; con fino a 1 mm in più il
2x20 resta comunque innestato. Dal fondo va la vite da 8, che entra 2,7 mm nella F-F: quella da 12
entrerebbe 6,7 mm e toccherebbe il maschio della M-F, che dall'alto entra 3,4 mm. Dal coperchio la
vite da 8 entra 5,6 mm nella M-F.

```powershell
& 'C:\Program Files\OpenSCAD\openscad.exe' -o tray.stl -D 'part="tray"' case.scad
& 'C:\Program Files\OpenSCAD\openscad.exe' -o lid.stl  -D 'part="lid"'  case.scad
& 'C:\Program Files\OpenSCAD\openscad.exe' -o assembly.png --viewall --autocenter -D 'part="assembly"' case.scad
```

Gli STL in questa cartella sono quelli esportati da qui (OpenSCAD: `Simple: yes`) e controllati con
`hardware/scripts/check-stl.py`: solidi chiusi, 0 lati aperti, un pezzo solo; corpo 49,5 cm³,
coperchio 19,7 cm³. `poderebot-io.step` è il modello 3D della scheda (`scripts/build.ps1 -Step`):
mancano i morsetti J2-J9 e il fusibile F1, perché KiCad non ha i loro modelli 3D, quindi per
quegli ingombri valgono le scatole di `part="assembly"`.

## Misure del case

| Voce | Valore |
|---|---|
| Ingombro esterno | 121,0 × 70,2 × 40,0 mm (con le alette di fissaggio 144,4 × 70,2), misurato sull'STL |
| Altezza montata | 42,6 mm (coperchio a z 40,2 + piastra 2,4), più le teste delle viti del coperchio; quelle dal fondo stanno nelle sedi da Ø5,5 × 2,0 mm |
| Vano interno | 117,0 × 66,2 mm, angoli raggiati di 1 mm, parete 2 mm anche agli angoli (1,997 misurato sull'STL), fondo 3 mm; coperchio 121,0 × 70,2 × 4,39 (piastra 2,4 + labbro) |
| Piano della scheda | z 18,6 mm dal fondo (3 di fondo + 3 di appoggi Ø6 + 1,6 di Pi + 11 di distanziali) |
| Pilastrino | Ø5 da z 3 a 18,6, sotto la scheda in x 8,5, y 28 (case x 24,5, y 38) |
| Coperchio | appoggia sui distanziali da 20 mm: z 40,2; il bordo del corpo resta 0,2 mm sotto |
| Componente più alto | J10 con il Dupont, circa 16,5 mm sopra la scheda (z 36,7); poi F1 14 mm (datasheet Bourns, altezza massima), C1 12 mm, relè 10,7 |
| Fori M2,5 | passo 58 × 49, a 3,5 mm dai bordi del Pi, come le revisioni precedenti |

## Aperture

| Parete | Apertura | Dove |
|---|---|---|
| Fronte (y = 0) | micro-USB larga 12, HDMI larga 22, audio Ø 9 | a livello del Pi |
| Fronte | finestra dei morsetti J2-J5, 52 × 11,6 mm | da z 19,6 a 31,2: ci passano solo i fili, i corpi alti 10 mm restano 7,4 mm dentro la parete |
| Destro (x = 121) | USB 2×2 (32 × 17), Ethernet (16 × 15) | a livello del Pi |
| Destro | feritoia 41,5 × 6,5 mm da z 26,1 a 32,6 | da lì escono i cavi di J6, J8 e J9, che passano sopra le prese USB (alte 16 mm); fra il taglio delle USB (fino a z 24,1) e la feritoia resta una costola di 2 mm |
| Sinistro (x = 0) | 4 feritoie 3 × 10 mm, da z 6 a 16 | ingresso dell'aria sotto la sporgenza della scheda (case y 26,75..49,25), al posto dello sportello della micro-SD |
| Sinistro | due fori Ø 8 con passacavo | cavo di J7 (y 43,1, z 22,2..30,2) e cavetto Dupont di J10 (y 18,6, z 27,5..35,5) |
| Dietro (y = 70,2) | 8 feritoie 3 × 10 mm, da z 21,2 a 31,2 | sopra il piano della scheda, case x 43..91,5 (scheda x 27..75,5) |
| Coperchio | 7 feritoie 2,4 × 41,8 mm | sopra i sei relè |
| Coperchio | tre frecce incise 0,6 mm | sulla faccia esterna, verso il lato dei morsetti J2-J5 |

## Stampa

Dove va: il case sta **all'interno**, su un mobile, non al sole. Il materiale scelto è il nylon
**SLS 3201PA-F** su JLC3DP, il più economico dei preventivi: è un PA12 come il MJF, non richiede
supporti e non si imbarca. Nessuna vite filetta la plastica (lavorano tutte nei distanziali), quindi
andrebbe bene anche la resina SLA 9600; in FDM l'alternativa è l'ABS.

Il corpo si stampa sul fondo, il coperchio sulla faccia esterna con il labbro in alto. Con SLS e MJF
non serve nessun supporto. Se lo stampi in FDM, servono supporti solo dentro tre aperture, dove il tetto
è un ponte lungo:

- la finestra dei morsetti J2-J5, 52 mm, tetto a z 31,2;
- la feritoia destra sopra le prese USB, 41,5 mm, tetto a z 32,6;
- il taglio delle USB, 32 mm, tetto a z 24,1.

Le feritoie da 3 mm, i fori tondi e il pilastrino non ne hanno bisogno.

## Cosa cambia rispetto al case della revisione C

| Zona | Revisione C | Revisione D |
|---|---|---|
| Ingombro | 109,5 × 70,2 × 35 mm | 121,0 × 70,2 × 40 mm |
| Sinistro | 2,5 mm fra scheda e parete | 14 mm: i fili di J7 piegano verso il foro |
| Distanziali alti | 15 mm | 20 mm, per J10 con il Dupont |
| Destro | feritoia da z 24,7, con 0,6 mm di plastica sopra il taglio delle USB | feritoia da z 26,1 (costola di 2 mm), davanti all'ingresso dei fili di J6, J8 e J9 |
| Modello di controllo | relè a x 24,5 e 47,6, F1 alto 4 mm e fuori posto | colonna destra dei relè a x 46,6, J6/J8/J9 a x 67,6..76,5, F1 sui suoi piedini e alto 14 mm |
| Dietro | 8 feritoie 3 × 8 fra Pi e scheda | 8 feritoie 3 × 10 sopra la scheda, da z 21,2 |
| Sinistro, in basso | sportello micro-SD | 4 feritoie d'ingresso 3 × 10 e un pilastrino Ø5 sotto la scheda |
| Foro di J10 | centro z 25,2 | centro z 31,5 |
| Appoggi del Pi e angoli | appoggi Ø7, vano a spigolo vivo (parete 1,59 agli angoli) | appoggi Ø6, raggio interno 1 mm (parete 2,0) |
| Coperchio | senza verso | tre frecce incise verso i morsetti J2-J5 |

## Da verificare

Gli STL sono generati e guardati in anteprima con `part="assembly"`, ma non stampati. In particolare
vanno provati:

- le spine vere di HDMI e micro-USB nelle finestre del fronte (22 × 12 e 12 × 8): il bordo del Pi sta
  8 mm dentro la parete;
- il passaggio dei fili dei morsetti J2-J5 attraverso la finestra del fronte;
- il cavo di J7 e il cavetto di J10 nei due fori da 8 mm del lato sinistro: il cavetto di J10 deve
  piegare nei 3,5 mm fra il Dupont e il coperchio e la flangia del passacavo deve restare sotto il
  labbro (z 38,2);
- i cavi di J6, J8 e J9 nella feritoia destra, sopra le prese USB;
- la tenuta del coperchio con i distanziali da 20 mm, e il labbro con gli angoli raggiati;
- il pilastrino sotto la scheda: deve toccarla senza incurvarla (le tolleranze di Pi e distanziali
  sommate arrivano a qualche decimo); se la solleva, portare `prop_gap` in `case.scad` a 0,2 mm. Il
  suo bordo sta 0,56 mm dal rame più vicino e circa 1,5 mm dalla punta della micro-SD;
- la temperatura del Pi a coperchio chiuso, con le nuove feritoie d'ingresso a sinistra e quelle di
  dietro sopra la scheda.
