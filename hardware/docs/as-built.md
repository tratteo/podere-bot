# As-built: com'è l'impianto oggi

Fotografia dello stato attuale, ricavata dal codice del bot e dalla descrizione dell'impianto. Serve
a due cose: non perdere informazione quando si smonta, e poter tornare indietro se la scheda nuova
non funziona.

## Cosa comanda il sistema

Quattro relè elettromeccanici da banco (moduli tipo Arduino, con optoaccoppiatore e transistor a
bordo) alimentati dai 5 V del Raspberry. Ogni modulo ha `IN` collegato direttamente a un pin del
Raspberry, `GND` in comune con il Raspberry, e usa `COM` e `NO` per il carico.

| Canale | Pin BCM | Pin fisico | Comportamento nel codice | Carico |
|--------|---------|------------|--------------------------|--------|
| Luci cancello | 17 | 11 | impulso 600 ms, toglie e rimette | ingresso del cancello |
| Cancello automatico | 22 | 15 | impulso 600 ms | ingresso del cancello |
| Cancello pedonale | 27 | 13 | impulso 600 ms | ingresso del cancello |
| Caldaia | 18 | 12 | stato continuo, alto = acceso | ingresso termostato della caldaia, **260 V in continua** |

L'impulso di 600 ms è in `GateDriver.OPEN_IMPULSE_DURATION_MS`: i cancelli e le luci si comandano con
un contatto momentaneo, la caldaia con un contatto mantenuto. Tutti i canali sono attivi alti, quindi
`PinHigh` eccita il relè.

## Sonda di temperatura

DS18B20 su bus 1-Wire, pin BCM 4 (fisico 7), alimentata a 5 V, ground comune, pull-up affidato alla
resistenza interna del Raspberry. Il kernel la espone in `/sys/bus/w1/devices/28-*/w1_slave` tramite
`dtoverlay=w1-gpio` in `config.txt`, e `OneWireEmbeddedTemperatureDriver` legge il primo sensore che
trova. Cavo attuale: circa 60 cm.

## Alimentazione

Raspberry Pi 3 B+, alimentato dal connettore micro-USB. Il 5 V del connettore 40 pin è lo stesso rail
dell'ingresso, protetto da un polifusibile, e da lì prendono tensione le bobine dei quattro relè.
L'assorbimento non è mai stato misurato.

## Punti dolenti dichiarati

- I moduli relè sono grandi e stanno in una scatola di derivazione piccola, con i fili in mezzo.
- I 5 V e i GND sono distribuiti con fili volanti, senza un punto di raccolta.
- I jumper Dupont sui pin del Raspberry ballano, e quando se ne stacca uno rimetterli nell'ordine
  giusto è un lavoro da indovini.

## Cosa manca e va misurato prima di ordinare

| Dato | Perché serve | Come si misura |
|------|--------------|----------------|
| Modello e corrente dell'alimentatore del Pi | 4 bobine aggiungono ~300 mA | etichetta dell'alimentatore |
| Tensione del contatto caldaia | **misurata: 260 V in continua, 0 V in alternata** (caldaia a condensazione Daikin, ingresso X2M 5-6). Da provare l'ingresso OpenTherm X1M 3-4, ADR-006 | fatto |
| Cavo verso la caldaia | doppino, circa 30 m | fatto |
| Tensione degli ingressi dei cancelli | **misurata: 14 V in alternata** | fatto |
| Corrente nei contatti dei cancelli | carico minimo dei relè, ADR-016 | tester in mA fra i due fili, il cancello parte |
| Distanza scheda - scatola a muro | lunghezza del cavo di comando | metro |
| Sezione e percorso dei cavi esistenti | riuso o sostituzione | ispezione |
| Foto della scatola attuale e del quadro | ingombri e passaggi | foto |

## Cosa si butta e cosa si tiene

Si buttano i quattro moduli relè e i jumper. Si tengono i cavi verso cancelli e caldaia, il
Raspberry, l'alimentatore e la sonda. La scheda nuova si collega agli stessi capi, quindi il ritorno
all'indietro è: rimettere i moduli, ricollegare i quattro `IN`, riaccendere. Vale la pena tenere i
moduli in un cassetto finché la scheda non ha passato un inverno.
