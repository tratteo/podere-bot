# Case stampato

- `case.scad` è il modello parametrico: misure, distanziali e aperture stanno in testa al file.
  `part="assembly"` mostra il corpo con Pi, scheda e componenti in trasparenza, per controllare gli
  ingombri senza stampare.
- `tray.stl` (corpo) e `lid.stl` (coperchio) sono i pezzi da stampare.
- `poderebot-io.step` / `.stl` sono il modello 3D della scheda esportato da KiCad. KiCad non ha i
  modelli dei morsetti, quindi lì mancano.

```powershell
$o = "C:\Program Files\OpenSCAD\openscad.exe"
& $o -o tray.stl -D 'part="tray"' case.scad
& $o -o lid.stl  -D 'part="lid"'  case.scad
```

Lo STEP della scheda si rigenera con `pwsh hardware/rev-a/scripts/build.ps1 -Step`.

## Montaggio

Dal basso verso l'alto, la minuteria è in `hardware/rev-a/fab/bom.md`:

1. Quattro viti M2,5 × 10 dal fondo del corpo, attraverso i fori del Pi.
2. Sopra il Pi, quattro distanziali femmina-femmina da 11 mm avvitati sulle viti.
3. La scheda, infilata sui 40 pin e appoggiata sui distanziali.
4. Quattro distanziali maschio-femmina da 15 mm: il maschio passa nei fori della scheda e si avvita
   nei distanziali da 11.
5. Cavi nei morsetti, poi il coperchio con quattro viti M2,5 × 6 nei distanziali da 15.

## Per la stampa

| Parametro | Valore |
|-----------|--------|
| Materiale | PETG, non PLA |
| Ugello | 0,4 mm |
| Altezza strato | 0,2 mm |
| Perimetri | 4 |
| Riempimento | 20-30% |
| Supporti | nessuno |

Il corpo si stampa sul fondo, il coperchio sulla faccia esterna con il labbro verso l'alto. Le
aperture nelle pareti hanno il lato superiore dritto, che la stampante fa a ponte.

## Prova di accoppiamento prima di stampare tutto

Stampare solo i primi 20 mm del corpo (taglio del modello nello slicer) verifica fori delle viti,
appoggi del Pi, fessura della micro-SD e aperture di micro-USB, HDMI e audio con pochi grammi di
filamento. Ha senso solo stampando in proprio: con un servizio come JLC3DP conviene ordinare i pezzi
interi.
