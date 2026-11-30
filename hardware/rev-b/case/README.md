# Case della revisione B

`case.scad` è la copia del case della revisione A con le aperture rifatte per la scheda nuova. Il
montaggio non cambia: quattro viti M2,5 dal fondo, quattro distanziali F-F da 11 mm fra Pi e scheda,
quattro M-F da 15 mm fra scheda e coperchio.

```powershell
& 'C:\Program Files\OpenSCAD\openscad.exe' -o tray.stl -D 'part="tray"' case.scad
& 'C:\Program Files\OpenSCAD\openscad.exe' -o lid.stl  -D 'part="lid"'  case.scad
```

Gli STL in questa cartella sono quelli esportati da qui.

## Cosa cambia rispetto al case della revisione A

| Zona | Prima | Adesso |
|---|---|---|
| Altezza | distanziali alti da 15 mm, componente più alto 11,5 (C1) | invariata: il 34.51 arriva a 11,5 mm sopra la scheda (misurato sul modello 3D KiCad), F1 resta a 14 piegato sulla scheda |
| Fronte | finestra morsetti J2-J5 larga 49,1 mm | 48,4 mm spostata di 2 mm, per coprire J5 fino a x 60,3 e lasciare margine |
| Lato destro | solo le finestre delle prese USB ed Ethernet | le finestre salgono di 8 mm sopra la scheda: da lì escono i cavi di J6, J8 e J9, che stanno sul bordo destro della HAT e passano sopra le prese del Pi |
| Lato sinistro | foro da 8 mm per il cavo di J7 | più un foro da 6 mm a y 12 per il cavetto Dupont di J10 |
| Coperchio | feritoie sopra i relè (4 pezzi larghi) | sette feritoie larghe 2,4 mm sopra la colonna dei sei relè |

Il foro della sonda sul fronte è stato tolto: J6 è passato sul bordo destro, quindi il suo cavo esce
insieme a quelli di J8 e J9.

## Da verificare

Gli STL non sono stati stampati. In particolare vanno provati: il passaggio dei cavi di J8 e J9
sopra le prese USB (8 mm di spazio, il cavo deve stare basso), la tenuta del coperchio con i
distanziali da 15 mm e l'ingombro del cavetto Dupont di J10, che sporge dalla scheda di circa 12 mm
in verticale.
