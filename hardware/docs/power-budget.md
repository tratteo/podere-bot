# Bilancio di potenza e conti termici

I numeri sono dimensionati con un margine, non misurati. Quando in F3 arrivano i datasheet dei
componenti scelti, i valori vanno sostituiti e i conti rifatti: le formule restano.

## Correnti sul rail 5 V della scheda

| Carico | Corrente | Note |
|--------|---------:|------|
| Bobine dei relè (4) | 4 × 90 mA = 360 mA | bobina da 5 V, 70-80 mA tipici, 90 mA come caso peggiore |
| Ingressi SSR (2) | 2 × 20 mA = 40 mA | ingresso 3-32 VDC, ~10 mA tipici |
| LED di stato (5) | 15 mA | 470 Ω da 3,3 V, ~3 mA ciascuno |
| Bus 1-Wire | 2 mA | DS18B20 in conversione |
| **Totale scheda** | **~420 mA** | |
| Raspberry Pi 3 B+ | 500-700 mA | dipende dal carico, non misurato |
| **Totale impianto** | **~1,1 A** | su un alimentatore da 2,5 A, 45% di margine |

Il 5 V entra da due pin (2 e 4) in parallelo, passa un polifusibile da 1,1 A e alimenta le bobine.
La capacità di spunto la danno 470 µF sul rail bobine più 10 µF e 100 nF vicino all'ULN.

## Dissipazione dell'ULN2803A

Un Darlington saturo cade di circa 1,3 V a 100 mA.

```
P_canale = V_ce(sat) × I_bobina = 1,3 V × 0,071 A = 92 mW
P_totale = 7 × 92 mW = 0,65 W          (tutti e sette i canali accesi insieme)
ΔT       = θJA × P = 70 °C/W × 0,65 W = +45 °C
```

Con 40 °C dentro il case il die sta a ~85 °C, sotto i 125 °C del datasheet. Nella pratica i canali
accesi insieme sono uno o due (i cancelli sono impulsi da 600 ms), quindi la dissipazione reale è
dieci volte più bassa. Il DIP-18 va saldato con un po' di rame sui pad, non in un angolo isolato.

## Sezioni delle piste, 1 oz di rame

| Net | Corrente | Larghezza | Perché |
|-----|---------:|-----------|--------|
| `+5V` | 0,42 A | 0,5 mm | 1 A per 0,5 mm con 10 °C di aumento |
| `+5V` verso le bobine | 0,36 A | 0,8 mm | condivisa da 4 relè |
| `GND` | 0,42 A | piano di rame | ritorno unico, niente stelle a mano |
| `+3V3` | 20 mA | 0,25 mm | solo pull-up e LED |
| `OW_DATA` | 2 mA | 0,25 mm | |
| Contatti `COM`/`NO` | bassa | 1 mm | prudenza: se un domani ci attacchi un carico vero |

Caduta sul rail 5 V: 0,42 A su 100 mm di pista da 0,5 mm sono circa 0,1 V, il 2%. Trascurabile.

## Lato 230 V, nella scatola a muro

```
I_carico  = P / V = 1000 W / 230 V = 4,35 A
SSR        = 15 A nominali, derating 50% -> 7,5 A, margine 1,7x sul carico
Fusibile   = 6,3 A ritardato per uscita
Cavo       = 1,5 mm², portata 10 A in tubo
P_ssr      = V_drop × I = 1,5 V × 4,35 A = 6,5 W per canale a pieno carico
```

Due SSR a pieno carico sono 13 W dentro la scatola. Con un dissipatore da 2 °C/W la giunzione sale
di ~13 °C sopra la piastra, ma i 13 W scaldano anche l'aria interna: serve un contenitore con piastra
metallica o una membrana di ventilazione, altrimenti dentro sali di 15-25 °C sopra l'ambiente. Il
dimensionamento della scatola è in `enclosure.md`.

Se il carico è alogeno, lo spunto a freddo è circa 10 volte la corrente nominale per pochi
millisecondi: lo zero-cross dell'SSR aiuta, e il fusibile ritardato non salta. Se è LED, lo spunto
viene dai condensatori degli alimentatori, e la corrente di fuga dell'SSR da spento non si vede
perché il carico è grande.
