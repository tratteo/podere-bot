# Case del nodo sonda ESP32

Contenitore per un modulo ESP32 da **52 × 28 mm** (la variante con i fori), usato come nodo che legge
una **DS18B20** su cavo e manda la temperatura al bot via Wi-Fi. Il modulo si alimenta dalla USB-C
sul lato corto. È un dispositivo a parte, indipendente dalla scheda del Pi.

`esp32-sensor-case.scad` è il modello parametrico: le misure stanno in testa al file e la parte da
esportare si sceglie con `-D 'part="..."'`; `part="assembly"` mostra il contenuto in trasparenza.

```powershell
$o = "C:\Program Files\OpenSCAD\openscad.exe"
& $o -o esp32-sensor-tray.stl --export-format binstl -D 'part="tray"' esp32-sensor-case.scad
& $o -o esp32-sensor-lid.stl  --export-format binstl -D 'part="lid"'  esp32-sensor-case.scad
```

`hardware/scripts/check-stl.py` legge gli STL e dice volume, ingombri, lati aperti e numero di
pezzi: prima di mandare un file in stampa deve dare `lati aperti 0` e `pezzi 1`.

```powershell
python hardware\scripts\check-stl.py esp32-sensor-tray.stl esp32-sensor-lid.stl
```

## Layout

```
        lato sonda (-x)                      lato USB-C (+x)
   ┌───────────────┬───────────────────────────────┬──────────┐
   │  collare Ø8   │  modulo 52 × 28               │  USB-C   │
   │  e foro Ø5  ○ │  su 4 distanziali M2,5 × 10   │  tacca   │
   │               │  nelle sedi del fondo         │  14 mm   │
   │  fascetta ⋯   │                               │          │
   └───────────────┴───────────────────────────────┴──────────┘
        alette a pavimento sul lato -y, fori Ø4,5
```

- Il modulo si fissa con **quattro distanziali M2,5 × 10 femmina-femmina** in nylon, uno per foro,
  appoggiati in quattro sedi esagonali da 0,5 mm nel fondo (la sede esagonale impedisce al
  distanziale di girare mentre avviti), e **quattro viti M2,5 × 8** (o × 6) dall'alto con rondella.
  La scheda sta 11,5 mm sopra la base esterna, cioè 9,5 sopra il fondo interno, quindi i pin
  maschi interi (8,5 mm) non toccano.
- La scheda **entra dall'alto, a coperchio aperto**: le quattro colonne alte ai lati servono solo alle
  viti del coperchio e stanno fuori dal suo ingombro (0,6 mm per lato), quindi si appoggia sui
  distanziali senza infilarsi in nessuna guida.
- **I fori del PCB sono una quota del modello**: `hole_dx = 47` e `hole_dy = 23`, misurati sulla
  scheda (2,5 mm dai bordi). Il distanziale esagonale arriva a 3,18 mm dal centro del foro e il
  pettine dei pin sporge 1,27 mm dal centro del pin: se il primo pin di una fila sta a meno di
  7 mm dal bordo corto, il distanziale del foro d'angolo lo tocca, e quei pin non si saldano.
- **USB-C a +x**: tacca di 14 mm aperta verso l'alto, da z 11,2, chiusa dal coperchio. Una finestra
  di 11 × 4,5 non basta: l'overmold della spina (circa 12,4 × 6,5) si ferma sulla faccia esterna e
  il connettore resta 2 mm fuori. Fra la faccia del connettore e la parete interna restano 0,5 mm,
  così la spina entra fino in fondo. Il connettore deve stare sul lato corto e in mezzo alla
  larghezza: va guardato prima di ordinare.
- **Sonda a -x**: il cavo esce da un foro Ø5 nella parete, sotto il piano della scheda, con un
  collare esterno Ø8 per la colla a caldo. Dentro, due colonnine a 6 mm permettono di passare una
  fascetta e scaricare la trazione prima dei saldati.
- **Coperchio**: piastra da 2,8 mm con quattro viti **M2,5 × 8** in acciaio nelle colonne sulle
  pareti lunghe, a 14 mm dai lati corti. Niente labbro né incastro: si centra con le viti, e per
  la pioggia si mette un filo di silicone nella battuta.
- **Fissaggio**: due alette a pavimento sul lato -y con fori Ø4,5, come il case del Pi.

## Quote

| Elemento | Misura |
|----------|--------|
| Esterno | 60 × 40 × 21,9 mm (con alette e collare 61,5 × 50) |
| Cavità | 56 × 36 × 17,1 mm |
| Piano della scheda | z = 11,5 mm dalla base esterna (9,5 sopra il fondo interno), spessore 1,6 |
| Sotto la scheda | 9,5 mm, per i pin maschi da 8,5 |
| Gioco scheda | 2,0 mm a -x, 2,0 a +x (connettore), 0,6 per lato in y |
| Fori del PCB | 47 × 23 mm, cioè 2,5 mm dai bordi |
| Volume del modello | 12,2 cm³ il corpo, 6,6 cm³ il coperchio |

Anteprima: `esp32-sensor-loaded.png` (scheda montata, coperchio via), `esp32-sensor-open.png`
(corpo vuoto) e `esp32-sensor-closed.png` (chiuso).

Il coperchio chiude con quattro viti M2,5 × 8 nelle colonne sulle pareti lunghe. Le teste restano
sopra il coperchio: un incasso da 5 mm lasciava solo 0,6 mm fra l'incasso e il bordo, e JLC3DP lo
segnala come parete sottile.

## Montaggio

1. Con la scheda ancora fuori dal case, saldare i tre fili della sonda (3V3, GND, dati) ai pin,
   passarli sotto la scheda, tra le due colonnine, e stringere la fascetta a 20 mm dal foro senza
   schiacciare il cavo.
2. Infilare il cavo nel foro Ø5 e dare una goccia di colla a caldo sul collare esterno.
3. Infilare i quattro distanziali nelle sedi esagonali del fondo.
4. Appoggiare la scheda sui distanziali dall'alto, a coperchio aperto: scende fra le quattro colonne
   con 0,6 mm di gioco per lato, e la USB-C deve guardare la tacca, aperta verso l'alto.
5. Quattro viti M2,5 × 8 con rondella dall'alto nei distanziali, senza stringere: il nylon spanato
   non tiene più.
6. Chiudere con le quattro viti M2,5 × 8 nelle colonne del corpo.

La DS18B20 va a 3,3 V con pull-up da 4,7 kΩ verso 3,3 V, come sul Pi (ADR-007). Il GPIO è libero:
GPIO4 è quello usato oggi dal bot e va bene anche qui. Il cavo da 60 cm arriva con la sonda: non
allungarlo oltre i 2-3 m senza cambiare il pull-up.

Il case non è stagno. Va messo sotto un tetto o in un locale chiuso, non appeso al muro con la
tacca USB rivolta al cielo.

## Stampa e ordine su JLC3DP

Due file, un pezzo per file, unità millimetri:

| File | Pezzo | Volume |
|------|-------|--------|
| `esp32-sensor-tray.stl` | corpo, si stampa sul fondo | 12,2 cm³ |
| `esp32-sensor-lid.stl` | coperchio, si stampa sulla faccia esterna | 6,6 cm³ |

- Materiale scelto: nylon **SLS 3201PA-F**, il più economico dei preventivi; le viti in acciaio del
  coperchio filettano bene nel PA12. Dentro casa va bene anche una resina tenace (8001 o 9600), ma le
  viti nelle colonne sono il punto in cui la resina fragile si crepa. All'aperto la resina no: al
  sole ingiallisce e con il freddo diventa fragile.
- Pareti da 2 mm, dettaglio più sottile 1,2 mm. Con SLS e MJF non serve nessun supporto; in resina JLC
  aggiunge i supporti alle sporgenze (tacca USB e collare) e li toglie. Il coperchio non ha incassi
  per le teste delle viti: un incasso da 5 mm lasciava 0,6 mm fra incasso e bordo, che il controllo
  di JLC3DP segnala come parete sottile.
- Si caricano i due STL come due pezzi distinti, una coppia per sensore, e si ordina insieme al
  resto. Il preventivo deve riportare **61,5 × 50 × 19,1 mm** per il corpo (con collare e alette;
  60 × 40 × 21,9 è il totale con il coperchio) e **60 × 40 × 2,8 mm** per il coperchio.

## Materiale, per ogni nodo

| Qtà | Pezzo | Dove va |
|----:|-------|---------|
| 1 | Modulo ESP32 52 × 28 mm, variante con fori, USB-C | dentro il case, sui distanziali |
| 1 | Sonda DS18B20 su cavo da 60 cm, tre fili | foro Ø5 lato sonda, fascetta sulle colonnine |
| 1 | Resistenza 4,7 kΩ | pull-up dei dati verso 3,3 V, dentro il case |
| 4 | Distanziale M2,5 × 10 femmina-femmina, nylon (kit) | sotto la scheda, nelle sedi del fondo |
| 4 | Vite M2,5 × 8 + rondella (kit) | dall'alto, scheda nei distanziali |
| 4 | Vite M2,5 × 8 in acciaio | coperchio nelle colonne del corpo |
| 2 | Tasselli e viti da 4 mm | alette di fissaggio |
| 1 | Alimentatore USB-C 5 V | fuori dal case, spina nella tacca |
