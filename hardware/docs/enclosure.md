# Case e contenitori

Due contenitori separati, per la ragione in `decisions.md` ADR-001 e ADR-004.

## Case del Pi e della scheda (stampato)

### Ingombri da rispettare

| Elemento | Misura |
|----------|--------|
| Raspberry Pi 3 B+ | 85 × 56 mm, fori M2.5 sul passo 58 × 49 |
| Scheda HAT | 65 × 56,5 mm, fori M2.5 sul passo 58 × 49, distanziali da 11 mm |
| Connettore 2×20 | 8,5 mm di plastica, più 11 mm di distanziale per l'HAT |
| Relè saldati | ~16 mm di altezza dal PCB |
| Morsetti 5,08 mm | ~10 mm di altezza, sporgono di ~5 mm oltre il bordo della scheda |
| Porte del Pi | micro-USB, HDMI, jack sul lato corto; Ethernet e 2 prese USB sul lato lungo |

### Volume interno

Circa **92 × 62 × 45 mm** interni, con pareti da 2 mm. La parte bassa ospita il Pi appoggiato su
quattro colonnine, la parte alta la scheda e i morsetti; il coperchio chiude sopra i morsetti.

### Aperture

- Lato corto: micro-USB per l'alimentazione, con un foro da 12 × 8 mm.
- Lato lungo: Ethernet e almeno una presa USB, le altre due possono restare coperte.
- Lato corto opposto: lo sportello dei morsetti J2-J5 e il passacavo per la sonda J6 e per il cavo di
  comando J7.
- Feritoie di ventilazione sulla parete opposta ai morsetti, con alette per non far entrare polvere
  direttamente. Il Pi 3 B+ scalda poco, non serve una ventola.
- Finestra per i LED di stato, in PETG trasparente o con un foro da 3 mm per canale.

### Dettagli costruttivi

- PETG, 4 perimetri, 20-30% di riempimento, 2 mm di parete. Non PLA: dentro un case chiuso d'estate
  il PLA si deforma.
- Inserti termici M3 per il coperchio, quattro viti. Niente viti autofilettanti su PETG stampato in
  FDM: dopo tre aperture la filettatura è andata.
- Alette di fissaggio a muro con due fori da 4 mm, o quattro piedini se va appoggiato.
- Stampe senza supporti: il coperchio si stampa in piano, il corpo in verticale con la faccia dei
  morsetti verso l'alto.
- Etichetta incisa o adesiva con `PODEREBOT`, la revisione e la mappa dei morsetti.

### Cosa resta aperto per F5

Le posizioni esatte dei morsetti, l'altezza definitiva del stack e il passaggio del cavo di comando
dipendono dal layout. Il modello parametrico in `case/case.scad` prende queste misure come parametri
in testa al file, così si adatta senza riscrivere la geometria.

## Scatola a muro per le luci (commerciale)

Non si stampa: il 230 V e i 13 W da smaltire chiedono un contenitore industriale.

- Contenitore da guida DIN, almeno 8 moduli, IP55, con piastra metallica o membrana di ventilazione.
- Due SSR da 15 A con dissipatore montato sulla guida.
- Due portafusibili con fusibile ritardato da 6,3 A, uno per uscita.
- Un MOV da 275 V.
- Morsetti da 2,5 mm² per fase, neutro, terra e uscite.
- Tre passacavi: alimentazione, uscite verso il giardino, cavo di comando a 5 V.
- Schema elettrico stampato e incollato dentro lo sportello, più etichetta `230 V` fuori.

La distanza fra la scatola e il case del Pi decide la lunghezza del cavo di comando. Fino a una
decina di metri un 6 vie da 0,25 mm² va bene senza altre precauzioni oltre alle TVS.
