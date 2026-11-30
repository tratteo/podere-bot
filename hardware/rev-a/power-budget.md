# Bilancio di potenza e conti termici

I valori dei componenti vengono dai datasheet dei produttori (copie in `hardware/datasheets/`, non
versionate); le larghezze delle piste dalla scheda routata.

## Correnti sul rail 5 V della scheda

| Carico | Corrente | Note |
|--------|---------:|------|
| Bobine dei relè sulla scheda (4) | 4 × 40 mA = 160 mA | Finder 32.21.7.005: 125 Ω, 40 mA a 5 V |
| Bobina del relè caldaia nella scatola a muro, solo variante B | ≤ 50 mA | relè d'interfaccia DIN 5 V, attraverso il contatto di K4 |
| Ingressi SSR (2) | 2 × 20 mA = 40 mA | ingresso 3-32 VDC, ~10 mA tipici |
| LED di presenza alimentazione | 3 mA | (5 V - 2 V) / 1 kΩ |
| Bus 1-Wire | 2 mA | dal 3,3 V del Pi, non dal 5 V |
| **Totale scheda** | **~255 mA** | tutti i canali accesi insieme, caso che non capita |
| Raspberry Pi 3 B+ | 500-700 mA | dipende dal carico, non misurato |
| **Totale impianto** | **~0,9 A** | su un alimentatore da 2,5 A |

Il 5 V entra da due pin (2 e 4) in parallelo e passa il polifusibile MF-R110 (1,1 A di tenuta,
2,2 A di intervento, 0,10-0,18 Ω): a 255 mA cade al massimo 0,05 V. La capacità di spunto la danno
470 µF più 10 µF e 100 nF sul rail.

## Tensione sulla bobina

Il relè scatta da 3,9 V e regge fino a 7,5 V. Caso peggiore, con il 5 V del Pi a 4,75 V:

| Driver | Caduta a 40 mA | Alla bobina | Margine sull'aggancio |
|--------|---------------:|------------:|----------------------:|
| ULN2803A (Darlington) | ~0,8-1,1 V (ST: 0,9 tip., 1,1 max a 100 mA) | 3,6-3,9 V | **nullo o negativo** |
| TBD62083APG (DMOS, montato) | ≤ 0,13 V (3,25 Ω max) | 4,58 V | 0,68 V |

Per questo la scheda monta il TBD62083APG (ADR-014).

## Dissipazione del driver

```
P_canale = R_on × I² = 3,25 Ω × (0,04 A)² = 5 mW
P_totale = 6 × 5 mW = 31 mW        (sei canali accesi insieme)
```

Trascurabile: il Darlington dell'ULN avrebbe dissipato 6 × 1 V × 0,04 A = 0,24 W.

## Sezioni delle piste, 1 oz di rame

| Net | Corrente | Larghezza | Perché |
|-----|---------:|-----------|--------|
| `+5V_PI`, `+5V` | 0,21 A | 0,5 mm | porta oltre 1 A con 10 °C di aumento |
| `GND` | 0,21 A | piano di rame | ritorno unico, niente stelle a mano |
| `+3V3` | 3 mA | 0,25 mm | pull-up, sonda e condensatore |
| Segnali, bobine, `OW_DATA` | ≤ 50 mA | 0,25 mm | |
| Contatti `COM`/`NO` | pochi mA | 0,25 mm | segnali verso le centrali dei cancelli (14 V AC); **non** adatti alla rete (ADR-006) |

Distanza minima misurata sulla scheda: 0,28 mm fra pista e piedino, 0,34 mm fra due piste.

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
dimensionamento della scatola è in `hardware/docs/enclosure.md`.

Se il carico è alogeno, lo spunto a freddo è circa 10 volte la corrente nominale per pochi
millisecondi: lo zero-cross dell'SSR aiuta, e il fusibile ritardato non salta. Se è LED, lo spunto
viene dai condensatori degli alimentatori, e la corrente di fuga dell'SSR da spento non si vede
perché il carico è grande.
