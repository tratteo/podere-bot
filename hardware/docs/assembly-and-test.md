# Montaggio e collaudo

## Cosa serve sul banco

Saldatore a punta fine, stagno da 0,7 mm con flussante, treccia dissaldante, alcool isopropilico,
multimetro, alimentatore da banco o alimentatore del Pi, un cacciavite da 2,5 mm per i morsetti,
pinza tronchese.

## Ordine di saldatura

Dal componente più basso al più alto, così la scheda appoggia sempre piatta.

1. Resistenze (pull-down, LED, 100 Ω del 1-Wire).
2. Diodo ESD e condensatori ceramici.
3. Zoccolo o ULN2803A saldato diretto. Consiglio: saldato diretto, un DIP-18 in più non serve e lo
   zoccolo aggiunge due saldature per piedino.
4. Condensatore elettrolitico da 470 µF, attenzione alla polarità.
5. Polifusibile.
6. LED di stato, attenzione al verso: il catodo verso la resistenza.
7. Morsetti J2-J7.
8. Relè: sono i più alti, vanno per ultimi perché dopo non si appoggia più niente.
9. Connettore 2×20 femmina, saldato dal lato componenti ma montato sul lato saldature: è l'unico
   pezzo che sta sotto la scheda. Prima di saldare, infilare il connettore su un Raspberry spento o
   su un pettine maschio 2×20, così i pin restano allineati mentre si scalda la plastica.

Dopo ogni gruppo: ispezione visiva in controluce, poi continuità.

## Collaudo, in ordine

### 1. Statico, scheda scollegata

- Nessun corto fra `+5V` e `GND`: multimetro in ohm, deve leggere almeno qualche kΩ (il 470 µF si
  carica, quindi la lettura sale).
- Nessun corto fra `+5V` e `+3V3`.
- Continuità fra i pin `GND` del connettore 2×20 e i pin `GND` dei morsetti.
- Ogni `GND` del connettore verso ogni altro `GND`.

### 2. Accensione senza carichi

Alimentare da un alimentatore da banco limitato a 300 mA, 5 V, fra pin 2 e pin 6 del connettore.
Consumo atteso a riposo: 15-20 mA (LED accesi, relè a riposo, ULN a riposo).

Se supera i 50 mA senza carichi, c'è un corto o un ULN montato al contrario. Spegnere.

### 3. Canale per canale, con il multimetro

Con l'alimentatore collegato, ponticellare a `+5V` un ingresso dell'ULN alla volta (pin 1-4 e 5-6
dell'ULN) e verificare:

| Prova | Atteso |
|-------|--------|
| Il relè scatta | clic udibile |
| Continuità fra `NO` e `COM` del morsetto | chiuso, pochi ohm |
| Il LED del canale | acceso |
| Consumo | +70-90 mA per canale |
| Lasciando l'ingresso aperto | relè a riposo, `NO`-`COM` aperto |

Il quinto punto è la prova del pull-down: se con l'ingresso libero il relè resta eccitato, il
pull-down manca o è freddo.

### 4. Connettore di comando

Con il multimetro fra `+5V` e `CTL1` del morsetto J7: 5 V quando l'ingresso dell'ULN è ponticellato,
0 V quando è libero. Lo stesso su `CTL2`. Verificare che `+5V` del J7 non abbia continuità verso
`GND`.

### 5. Sonda

Sulla scheda montata sul Pi, con la sonda collegata:

```bash
ls /sys/bus/w1/devices/
cat /sys/bus/w1/devices/28-*/w1_slave
```

La prima riga deve finire con `YES` e la seconda contenere `t=`. Se manca il bus, il problema è
`dtoverlay=w1-gpio` in `/boot/firmware/config.txt`; se il `t=` è `85000`, la sonda non risponde.

### 6. Integrazione con il bot

Prima senza carichi, poi con i carichi.

```bash
gpioset gpiochip0 17=1   # il relè delle luci deve scattare
gpioset gpiochip0 17=0
```

Poi avviare il bot e provare `/openauto`, `/openped`, il pulsante caldaia dal pannello, e controllare
che `Sistema › Sensori` veda la sonda. Attenzione: il bot all'avvio apre tutti i pin come uscite, e
questo è il motivo per cui la scheda deve avere i pull-down.

## Messa in servizio

In ordine di rischio crescente, e un passo alla volta:

1. Luci cancello e cancelli: sono impulsi, se qualcosa va storto il cancello si muove una volta.
2. Caldaia: verificare che il contatto pulito sia veramente pulito misurando la tensione sui fili
   prima di collegarli alla scheda.
3. Luci del giardino: prima con le luci scollegate e il multimetro sull'uscita dell'SSR, poi con il
   carico, e con l'elettricista presente.

## Ritorno all'indietro

Tenere i quattro moduli relè e i jumper in una busta con dentro questa scheda stampata. Il rollback è:
spegnere, togliere la HAT, rimettere i moduli, ricollegare i quattro `IN` ai pin 11, 15, 13, 12,
riaccendere. Il codice non cambia, perché la mappa dei pin è la stessa.
