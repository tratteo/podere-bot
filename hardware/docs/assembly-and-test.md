# Montaggio e collaudo

## Cosa serve sul banco

Saldatore a punta fine, stagno da 0,7 mm con flussante, treccia dissaldante, alcool isopropilico,
multimetro, alimentatore da banco o alimentatore del Pi, un cacciavite da 2,5 mm per i morsetti,
pinza tronchese.

## Ordine di saldatura

Dal componente più basso al più alto, così la scheda appoggia sempre piatta.

1. Resistenze (pull-down, LED, 100 Ω del 1-Wire).
2. Diodo ESD e condensatori ceramici.
3. Driver U1, **TBD62083APG** (non l'ULN2803A, ADR-014), saldato diretto: lo zoccolo aggiunge
   saldature e alza il componente. La tacca va verso il bordo superiore della scheda, come la
   serigrafia.
4. Condensatore elettrolitico da 470 µF, attenzione alla polarità.
5. Polifusibile.
6. LED di alimentazione D5, attenzione al verso: il catodo verso massa, l'anodo verso R11.
7. Morsetti J2-J7.
8. Relè K1-K4: sono i più alti, vanno per ultimi perché dopo non si appoggia più niente.
9. Connettore 2×20 femmina, saldato dal lato componenti ma montato sul lato saldature: è l'unico
   pezzo che sta sotto la scheda. Prima di saldare, infilare il connettore su un Raspberry spento o
   su un pettine maschio 2×20, così i pin restano allineati mentre si scalda la plastica.

Dopo ogni gruppo: ispezione visiva in controluce, poi continuità.

Due attenzioni:

- I piedini di massa del connettore 2×20, dell'U1 e dei condensatori sono collegati pieni al piano
  di rame: assorbono calore, servono punta più grossa e qualche secondo in più.
- Sotto la scheda, a 11 mm, c'è il Pi con il suo connettore PoE a 4 pin vicino all'U1. Tagliare a
  filo i reofori di tutti i componenti a foro passante prima di montare la scheda sul Pi.

## Collaudo, in ordine

### 1. Statico, scheda scollegata

- Nessun corto fra `+5V` e `GND`: multimetro in ohm, deve leggere almeno qualche kΩ (il 470 µF si
  carica, quindi la lettura sale).
- Nessun corto fra `+5V` e `+3V3`.
- Continuità fra i pin `GND` del connettore 2×20 e i pin `GND` dei morsetti.
- Ogni `GND` del connettore verso ogni altro `GND`.

### 2. Accensione senza carichi

Alimentare da un alimentatore da banco limitato a 300 mA, 5 V, fra pin 2 e pin 6 del connettore.
Consumo atteso a riposo: circa 3 mA, solo il LED di alimentazione.

Se supera i 30 mA senza carichi, c'è un corto o l'U1 è montato al contrario. Spegnere.

### 3. Canale per canale, con il multimetro

Con l'alimentatore collegato, collegare a `+3V3` (pin 1 del connettore) un ingresso dell'U1 alla
volta, pin 1-4 per i relè K1-K4 e 5-6 per i comandi luci, e verificare:

| Prova | Atteso |
|-------|--------|
| Il relè scatta | clic udibile |
| Continuità fra `NO` e `COM` del morsetto | chiuso, pochi ohm |
| Tensione fra `A1` e `A2` della bobina | almeno 4,6 V con l'alimentatore a 5 V |
| Consumo | +40 mA per canale |
| Lasciando l'ingresso aperto | relè a riposo, `NO`-`COM` aperto |

Si usa il 3,3 V e non il 5 V perché è il livello che darà il GPIO. L'ultimo punto è la prova del
pull-down: se con l'ingresso libero il relè resta eccitato, il pull-down manca o è freddo.

### 4. Connettore di comando

Con il multimetro fra `+5V` e `CTL1` del morsetto J7: 5 V quando l'ingresso dell'U1 è collegato a
`+3V3`, 0 V quando è libero. Lo stesso su `CTL2` (ingresso 6). Verificare che `+5V` del J7 non
abbia continuità verso `GND`.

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
   Prima di collegarli, misurare la corrente che passa nel contatto chiuso (tester in mA fra i due
   fili, il cancello parte). Sotto i 5 mA il relè funziona ma il contatto può ossidarsi negli anni
   (ADR-016): annotare il valore. La tensione misurata è 14 V in alternata.
2. Caldaia (ADR-006). Oggi i fili arrivano a X2M 5-6, a 260 V in continua, e così **non** vanno
   sulla scheda.
   - Prova prima la variante A: caldaia senza corrente da almeno 10 minuti, apri il coperchio e
     ribalta il pannello comandi (manuale d'installazione, sezione 5.1), sposta i due fili da X2M 5-6
     a X1M 3-4 e lascia il modulo relè attuale all'altro capo. Ridai corrente e accendi dal bot: la
     caldaia deve partire entro 15 secondi, spegnersi al comando e non mostrare U4-65. Se va, i due
     fili vanno su J5.
   - Se non va, rimetti i fili su X2M 5-6 e usa la variante B: relè DIN nella scatola a muro, collegato
     dall'elettricista; nel case due ponticelli J7.1 → J5.2 e J5.1 → J7.5. La scheda prende il posto
     dei moduli solo quando quel relè è installato.
3. Luci del giardino: prima con le luci scollegate e il multimetro sull'uscita dell'SSR, poi con il
   carico, e con l'elettricista presente.

## Ritorno all'indietro

Tenere i quattro moduli relè e i jumper in una busta con dentro questa scheda stampata. Il rollback è:
spegnere, togliere la HAT, rimettere i moduli, ricollegare i quattro `IN` ai pin 11, 15, 13, 12,
riaccendere. Il codice non cambia, perché la mappa dei pin è la stessa.
