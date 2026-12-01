# Case e contenitori

Due contenitori separati, per la ragione in `decisions.md` ADR-001 e ADR-004.

## Case del Pi e della scheda (stampato)

### Ingombri da rispettare

| Elemento | Misura |
|----------|--------|
| Raspberry Pi 3 B+ | 85 × 56 mm, fori M2,5 sul passo 58 × 49 a 3,5 mm dai bordi |
| Porte del Pi, lato lungo opposto al connettore 40 pin | micro-USB a x 10,6, HDMI a x 32 (alta 6,5), audio a x 53,5 (alta 6) |
| Porte del Pi, lato corto a x 85 | 2 × 2 USB a y 9 e 27 (alte 16), Ethernet a y 45,75 (alta 13,5) |
| Micro-SD | sotto il Pi, lato corto a x 0, sporge di ~2,5 mm |
| Scheda HAT | 65 × 56 mm, stessi fori del Pi |
| Pi → HAT | distanziali da 11 mm: 2,5 mm di base dei pin del Pi + 8,5 mm di connettore femmina |
| HAT → coperchio | distanziali da 15 mm |
| Componente più alto sulla HAT | elettrolitico C1, 11-12 mm; relè Finder ~10,7 mm; morsetti ~10 mm |
| Morsetti J2-J5 | lato lungo dei connettori del Pi, sopra micro-USB, HDMI e audio |
| J6 sonda / J7 comando | bordo destro della HAT (sopra il Pi) / bordo sinistro |

Le quote delle porte vengono dalla scheda prodotto del Raspberry Pi 3 B+ (micro-USB 10,6, HDMI 32,
audio 53,5, altezze); le posizioni in y di USB ed Ethernet sono quelle della famiglia B+.

### Dimensioni

Esterno circa **95 × 64 × 38 mm** con il coperchio, più due alette da 12 mm sui lati corti. Il Pi
poggia su quattro appoggi da 3 mm sopra un fondo da 3 mm.

### Aperture

- Lato micro-USB: micro-USB, HDMI e audio in basso, sopra la finestra dei morsetti J2-J5, e il foro
  per il cavo della sonda oltre il bordo della HAT.
- Lato corto destro: USB ed Ethernet, a tutta altezza.
- Lato corto sinistro: fessura della micro-SD e foro per il cavo di comando J7.
- Lato del connettore 40 pin: feritoie fra Pi e HAT. Il Pi 3 B+ scalda poco, non serve una ventola.
- Coperchio: feritoie sopra i relè.

### Dettagli costruttivi

- PETG, 4 perimetri, 20-30% di riempimento, 2 mm di parete. Non PLA: dentro un case chiuso d'estate
  il PLA si deforma.
- Il case non porta filetti: Pi, scheda e coperchio sono serrati dai distanziali (ADR-015).
- Alette di fissaggio a muro con fori da 4,5 mm.
- Stampe senza supporti: il corpo sul fondo, il coperchio sulla faccia esterna con il labbro in alto.
- Etichetta incisa o adesiva con `PODEREBOT`, la revisione e la mappa dei morsetti.

## Case del nodo sonda ESP32 (stampato)

Contenitore del nodo che legge la DS18B20 e manda la temperatura al bot via Wi-Fi: modulo ESP32 da
52 × 28 mm con fori, alimentato dalla USB-C.

| Elemento | Misura |
|----------|--------|
| Esterno | 60 × 40 × 21,9 mm (con alette 61,5 × 50) |
| Cavità | 56 × 36 × 17,1 mm |
| Modulo | su 4 distanziali M2,5 × 10 a z = 11,5 mm, 9,5 mm sotto per i pin maschi |
| Aperture | USB-C 11 × 4,5 sul lato +x; cavo sonda Ø5 con collare sul lato -x |
| Chiusura | quattro viti M2,5 × 8 autofilettanti, niente incastri |

Il modulo si avvita ai distanziali con quattro M2,5 × 6 dall'alto; il passo dei fori (`hole_dx`,
`hole_dy`) è una quota del modello e va misurato sulla scheda. Dettagli, montaggio e note per JLC3DP
in `hardware/sensore-esp32/README.md`.

## Scatola a muro per le luci e la caldaia (commerciale)

Non si stampa: il 230 V, i 260 V in continua del termostato e i 13 W da smaltire chiedono un
contenitore industriale.

- Contenitore da guida DIN, almeno 10 moduli, IP55, con piastra metallica o membrana di ventilazione.
- Due SSR da 15 A con dissipatore montato sulla guida.
- Due portafusibili con fusibile ritardato da 6,3 A, uno per uscita.
- Un MOV da 275 V.
- Solo in variante B: un relè d'interfaccia DIN con bobina 5 V DC per la caldaia (ADR-006).
- Morsetti da 2,5 mm² per fase, neutro, terra e uscite.
- Quattro passacavi: alimentazione, uscite verso il giardino, fili della caldaia, cavo di comando a
  5 V.
- Schema elettrico stampato e incollato dentro lo sportello, più etichetta `230 V` fuori.

La distanza fra la scatola e il case del Pi decide la lunghezza del cavo di comando. Fino a una
decina di metri un 6 vie da 0,25 mm² va bene: due SSR e una bobina portano meno di 0,1 A sul
`+5V`, cioè circa 0,1 V di caduta. Sulla scheda le linee di comando sono protette dai diodi di
ricircolo del driver; non ci sono TVS dedicate.
