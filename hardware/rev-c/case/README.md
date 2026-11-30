# Case della revisione C

`case.scad` è il case della revisione B rifatto sulle misure della scheda nuova: 80 × 60 mm, con il
Raspberry che occupa x 15..100 e quindi sporge a destra di 20 mm (prese USB ed Ethernet) mentre la
scheda sporge di 15 mm a sinistra (lato micro-SD) e di 4 mm davanti (oltre la fila dei morsetti).

Il montaggio non cambia:

```
4 viti M2,5 x 10 dal fondo -> Pi -> 4 distanziali F-F da 11 mm -> scheda
-> 4 distanziali M-F da 15 mm -> coperchio -> 4 viti M2,5 x 6
```

```powershell
& 'C:\Program Files\OpenSCAD\openscad.exe' -o tray.stl -D 'part="tray"' case.scad
& 'C:\Program Files\OpenSCAD\openscad.exe' -o lid.stl  -D 'part="lid"'  case.scad
& 'C:\Program Files\OpenSCAD\openscad.exe' -o assembly.png --viewall --autocenter -D 'part="assembly"' case.scad
```

Gli STL in questa cartella sono quelli esportati da qui; `poderebot-io.step` è il modello 3D della
scheda (`scripts/build.ps1 -Step`).

## Misure del case

| Voce | Valore |
|---|---|
| Ingombro esterno | 109,5 × 70,2 × 35,0 mm (con le alette di fissaggio 132,9 × 70,2), misurato sull'STL: 132,91 × 70,20 × 35,00 |
| Vano interno | 105,5 × 66,2 mm, parete 2 mm, fondo 3 mm; coperchio 109,50 × 70,20 × 4,39 (piastra 2,4 + labbro) |
| Piano della scheda | z 18,6 mm dal fondo (3 di fondo + 3 di pilastrini + 1,6 di Pi + 11 di distanziali) |
| Coperchio | appoggia sui distanziali da 15 mm: z 35,2; il bordo del corpo resta 0,2 mm sotto |
| Componente più alto | C1, 12 mm sopra la scheda (z 32,2); i relè 32.21 arrivano a 10,7 (z 30,9) |
| Fori M2,5 | passo 58 × 49, a 3,5 mm dai bordi del Pi, come la rev A e la rev B |

## Aperture

| Parete | Apertura | Dove |
|---|---|---|
| Fronte (y = 0) | micro-USB larga 12, HDMI larga 22, audio Ø 9 | a livello del Pi, come rev B |
| Fronte | finestra dei morsetti J2-J5, 52 × 11,6 mm | da z 19,6 a 31,2: ci passano i corpi alti 10 mm e i fili |
| Destro (x = 109,5) | USB 2×2 (32 × 17), Ethernet (16 × 15) | a livello del Pi |
| Destro | feritoia 42 × 6,5 mm da z 24,7 | da lì escono i cavi di J6, J8 e J9, che passano sopra le prese USB (alte 16 mm) |
| Sinistro (x = 0) | sportello micro-SD 15 × 4,1 mm | sotto la sporgenza della scheda, si arriva con un dito dal vano |
| Sinistro | due fori Ø 8 con passacavo | cavo di J7 (y 43,1) e cavetto Dupont di J10 (y 18,6) |
| Dietro (y = 70,2) | 8 feritoie 3 × 8 mm | fra Pi e scheda, sopra il processore |
| Coperchio | 7 feritoie 2,4 × 41,8 mm | sopra i sei relè |

## Cosa cambia rispetto al case della revisione B

| Zona | Revisione B | Revisione C |
|---|---|---|
| Ingombro | 91 × 60,4 × 35 mm | 109,5 × 70,2 × 35 mm: +15 mm a sinistra (sporta la scheda) e +4 mm davanti (i morsetti sono 1 mm più avanti e la scheda finisce 4 mm oltre il Pi) |
| Fronte | finestra morsetti 48,4 mm | 52 mm, spostata a x 24..76 per coprire J2-J5 (21,96..69,55) |
| Destro | feritoia dei cavi da z_hat_top + 4,5 | invariata, ma più lunga (42 mm) perché J6, J8 e J9 coprono y 7,5..49,2 |
| Sinistro | sportello micro-SD a filo del Pi | lo sportello resta, ma la parete è 15 mm più fuori: si infila la scheda dal vano, non dal bordo |
| Relè | 34.51 alti 11,5 | 32.21 alti 10,7: il coperchio resta a 15 mm, quindi 4,3 mm d'aria sopra i relè |
| Coperchio | 7 feritoie 2,4 × 26 mm | 7 feritoie 2,4 × 41,8 mm: i relè sono larghi 44 mm in due colonne |

## Da verificare

Gli STL sono generati e guardati in anteprima con `part="assembly"`, ma non stampati. In particolare
vanno provati:

- il passaggio dei fili dei morsetti J2-J5 attraverso la finestra del fronte, con i morsetti a 5 mm
  dalla parete;
- il cavo di J7 e il cavetto di J10 nei due fori da 8 mm del lato sinistro (J10 sporge in verticale
  di circa 12 mm, il cavetto deve stare basso);
- l'accesso alla micro-SD: la scheda copre il vano per 15 mm, quindi la scheda va sfilata o si
  infila la micro-SD prima di montare;
- la tenuta del coperchio con i distanziali da 15 mm.
