# Case stampato

- `case.scad` è il modello parametrico: misure del PCB, altezze dei morsetti e posizione delle
  aperture stanno in testa al file come parametri, la geometria viene dopo.
- `poderebot-io.step` è il modello 3D della scheda esportato da KiCad, serve per verificare gli
  ingombri senza aprire KiCad.
- `stl/` contiene i pezzi pronti da stampare, `step/` la versione per chi vuole modificarli.

Si rigenera lo STEP con `pwsh hardware/scripts/build.ps1 -Step`.

## Per la stampa

| Parametro | Valore |
|-----------|--------|
| Materiale | PETG, non PLA |
| Ugello | 0,4 mm |
| Altezza strato | 0,2 mm |
| Perimetri | 4 |
| Riempimento | 20-30% |
| Supporti | nessuno, il modello è orientato per evitarlo |

Pezzi: corpo e coperchio. Il corpo si stampa con la faccia dei morsetti verso l'alto, il coperchio in
piano sulla faccia esterna.

## Cosa dare al tuo amico

La cartella `stl/` e nient'altro: i due file, il materiale e la tabella qui sopra. Se preferisce
lavorare lui sull'orientamento, dagli anche `step/`, che apre in qualunque CAD.

## Prova di accoppiamento prima di stampare tutto

Stampare solo i primi 5 mm del corpo permette di verificare fori delle viti, sede del Pi e passaggio
dei morsetti con venti grammi di filamento invece di due etti. Con la scheda in mano si controlla
tutto quello che conta.
