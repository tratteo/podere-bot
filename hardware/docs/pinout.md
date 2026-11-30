# Mappa dei pin

Fonte di verità condivisa fra scheda e codice. Se cambia una riga qui, cambia anche
`appsettings.json` e la serigrafia della scheda.

## Raspberry Pi 3 B+, connettore 40 pin

Sono usati solo i pin da 1 a 20, che è il motivo del connettore 2×10 in posizione 1-20. La scheda
usa comunque un 2×20 completo: un 2×10 si infilerebbe anche girato o spostato di una fila.

| Pin fisico | BCM | Funzione | Chiave `appsettings.json` | Net scheda | Morsetto |
|-----------:|----:|----------|---------------------------|------------|----------|
| 1 | - | 3V3 | - | `+3V3` | J6.1 |
| 2 | - | 5V | - | `+5V` | J1 |
| 4 | - | 5V | - | `+5V` | J1 |
| 6, 9, 14, 20 | - | GND | - | `GND` | J1 |
| 7 | 4 | 1-Wire data | `OneWire:DevicesRoot` | `OW_DATA` | J6.3 |
| 11 | 17 | Luci cancello | `Pins:GatesLight` | `GPIO17` → U1.IN1 → RL1 | J2 |
| 12 | 18 | Caldaia | `Pins:Heating` | `GPIO18` → U1.IN4 → RL4 | J5 (variante B: J5 → J7.5 → relè DIN nella scatola a muro) |
| 13 | 27 | Cancello pedonale | `Pins:PedestrianGate` | `GPIO27` → U1.IN3 → RL3 | J4 |
| 15 | 22 | Cancello automatico | `Pins:AutomaticGate` | `GPIO22` → U1.IN2 → RL2 | J3 |
| 16 | 23 | Luci giardino A | `Pins:GardenLightA` (da aggiungere) | `GPIO23` → U1.IN5 → `CTL1` | J7.3 |
| 17 | - | 3V3 | - | `+3V3` | J6.1 |
| 18 | 24 | Luci giardino B | `Pins:GardenLightB` (da aggiungere) | `GPIO24` → U1.IN6 → `CTL2` | J7.4 |

I pin 23 e 24 sono riservati alle luci del giardino: la scheda li porta già al connettore, il codice
li aggiunge in F6. Fino ad allora restano bassi e le luci non si accendono.

## Connettori della scheda

### J1, connettore Raspberry 2×20 femmina, corpo alto 8,5 mm

Sotto la scheda, entra sui 40 pin del Pi. Popolato tutto, cablati solo i pin della tabella sopra.
Serigrafia `PIN 1` sul pin 1 e foro di riferimento. Con la base da 2,5 mm dei pin del Pi fa gli
11 mm dei distanziali; un connettore più alto lascerebbe la scheda appesa sopra le colonne.

### J2, J3, J4: morsetti 2 vie passo 5,0 mm, contatti cancelli

| Pin | Net | Colore filo |
|-----|-----|-------------|
| 1 | `RL1.NO` / `RL2.NO` / `RL3.NO` | marrone |
| 2 | `RL1.COM` / `RL2.COM` / `RL3.COM` | blu |

Contatti asciutti, nessuna tensione presente sulla scheda. Il morsetto regge 250 V, la scheda no:
solo bassa tensione (ADR-006).

### J5, morsetto 2 vie, caldaia (relè K4)

| Pin | Net | Variante A, OpenTherm | Variante B, scatola a muro |
|-----|-----|-----------------------|----------------------------|
| 1 | `RL4.NO` | un filo del doppino da X1M 3-4 della caldaia | ponticello verso J7.5 |
| 2 | `RL4.COM` | l'altro filo del doppino | ponticello da J7.1 (`+5V`) |

Contatto pulito, solo bassa tensione. I fili di X2M 5-6 della caldaia (260 V in continua) **non**
vanno mai qui: in quel caso si usa la variante B (ADR-006).

### J6, morsetto 3 vie, sonda

| Pin | Net | Colore filo |
|-----|-----|-------------|
| 1 | `+3V3` | rosso |
| 2 | `GND` | nero |
| 3 | `OW_DATA` | giallo |

**Cambio rispetto a oggi:** la sonda passa da 5 V a 3,3 V. Il DS18B20 accetta da 3,0 a 5,5 V, ma il
livello logico del bus è riferito alla sua alimentazione: a 5 V servirebbe un data line a 3,5 V
minimi, che un GPIO da 3,3 V non può dare. A 3,3 V è dentro specifica e la resistenza interna del
Raspberry non viene più scavalcata da un pull-up verso i 5 V. Il cavo è 60 cm, quindi il margine di
rumore non è un problema.

### J7, morsetto 6 vie, cavo di comando verso la scatola a muro

| Pin | Net | Funzione | Colore proposto |
|-----|-----|----------|-----------------|
| 1 | `+5V` | alimentazione degli ingressi SSR (e in variante B ponticello verso J5.2) | rosso |
| 2 | `GND` | riferimento | nero |
| 3 | `CTL1` | luce giardino A, chiusa a massa dal driver | giallo |
| 4 | `CTL2` | luce giardino B, chiusa a massa dal driver | verde |
| 5 | libero sul PCB | variante B: `+5V` commutato da K4 verso la bobina del relè caldaia | bianco |
| 6 | libero sul PCB | riserva | marrone |

J7.5 e J7.6 sul PCB non sono collegati a niente: servono solo come punti di serraggio per un filo
che arriva da un altro morsetto, insieme al conduttore del cavo.

Nella scatola a muro: `+5V` va a `IN+` di entrambi gli SSR, `CTL1` e `CTL2` ai rispettivi `IN-`. In
variante B il bianco va al `+` (A1) della bobina del relè caldaia e il nero (`GND`) al `-` (A2). La
massa del comando non è connessa in nessun modo alla rete: SSR e relè d'interfaccia sono isolati per
costruzione.

## Serigrafia minima

`PODEREBOT IO rev A`, data, il numero di revisione, `PIN 1`, il nome di ogni morsetto, `5V` e `3V3`
sui punti di test, e un QR che punta a questa cartella. Sul bordo, la scritta `SELV, nessuna rete`.
