# Mappa dei pin, revisione B

Fonte di verità condivisa fra scheda e codice. Se cambia una riga qui, cambiano anche
`appsettings.json` e la serigrafia della scheda. Rispetto alla revisione A
(`hardware/docs/pinout.md`) si aggiungono due GPIO (pin 22 e pin 32), due morsetti (J8, J9) e il
connettore a tre piedini J10; il resto è identico.

## Raspberry Pi 3 B+, connettore 40 pin

La scheda è un HAT completo (2×20), ma i pin usati sono sedici: i dodici della revisione A più il
22 e il 32. Con l'eccezione di quei due, tutto sta nelle prime venti posizioni.

| Pin fisico | BCM | Funzione | Chiave `appsettings.json` | Net scheda | Morsetto |
|-----------:|----:|----------|---------------------------|------------|----------|
| 1 | - | 3V3 | - | `+3V3` | J6.1 |
| 2, 4 | - | 5V | - | `+5V_PI` → F1 → `+5V` | J7.1, J10.1 |
| 6, 9, 14, 20 | - | GND | - | `GND` | J6.2, J7.2, J10.3 |
| 7 | 4 | 1-Wire data | `OneWire:DevicesRoot` | `OW_DATA` | J6.3 |
| 11 | 17 | Luci cancello | `Pins:GatesLight` | `GPIO17` → U1.1 (IN1) → K1 | J2 |
| 12 | 18 | Caldaia | `Pins:Heating` | `GPIO18` → U1.4 (IN4) → K4 **e** → R9 → `HEATING` → J10.2 | J5, J10.2 |
| 13 | 27 | Cancello pedonale | `Pins:PedestrianGate` | `GPIO27` → U1.3 (IN3) → K3 | J4 |
| 15 | 22 | Cancello automatico | `Pins:AutomaticGate` | `GPIO22` → U1.2 (IN2) → K2 | J3 |
| 16 | 23 | Luci giardino A | `Pins:GardenLightA` (da aggiungere) | `GPIO23` → U1.5 (IN5) → `CTL1` | J7.3 |
| 17 | - | 3V3 | - | `+3V3` | J6.1 |
| 18 | 24 | Luci giardino B | `Pins:GardenLightB` (da aggiungere) | `GPIO24` → U1.6 (IN6) → `CTL2` | J7.4 |
| **22** | **25** | **AUX 1 (nuovo in rev B)** | **`Pins:AuxRelay1` (da aggiungere)** | **`GPIO25` → U1.7 (IN7) → K5** | **J8** |
| **32** | **12** | **AUX 2 (nuovo in rev B)** | **`Pins:AuxRelay2` (da aggiungere)** | **`GPIO12` → U1.8 (IN8) → K6** | **J9** |

Nessun canale del driver resta libero: IN1…IN6 erano già usati, IN7 e IN8 sono i nuovi.

### Perché GPIO25 e GPIO12

Requisiti: pull-down di default all'avvio (quindi BCM 9…27, perché 0…8 hanno pull-up interni), non
UART (14, 15), non I2C (2, 3), non 1-Wire (4), non già usati in `appsettings.json` o nel codice.

- **GPIO25, pin 22**: libero, pull-down di default, nessuna funzione alternativa usata qui.
- **GPIO12, pin 32**: libero, pull-down di default, non UART/I2C/1-Wire. Unica avvertenza: è anche
  `PCM_CLK` (I2S): se un giorno si montasse una scheda audio I2S sul connettore da 40 pin, questo
  canale va spostato. Nessun'altra funzione lo rivendica su questa macchina.
- Pin 21 (GPIO9) sarebbe stato più vicino a U1 nel layout, ma è `SPI0 MISO`: preferito GPIO12, che
  la scheda non usa per niente, e tenuto libero il gruppo SPI per un uso futuro.

Con i pull-down interni dei BCM 9…27 e i 10 kΩ esterni (R7, R8) i due relè sono a riposo anche
prima che il servizio parta: la bobina non può eccitarsi durante il boot.

## Connettori della scheda

### J1, connettore Raspberry 2×20 femmina, corpo alto 8,5 mm

Sotto la scheda, entra sui 40 pin del Pi. Popolato tutto, cablati solo i pin della tabella sopra.
Serigrafia `PIN 1` sul pin 1. Con la base da 2,5 mm dei pin del Pi fa gli 11 mm dei distanziali.

### J2, J3, J4, J8, J9: morsetti 2 vie passo 5,0 mm (contatti asciutti)

| Morsetto | Serigrafia | Relè | Canale driver | Pin 1 (NO) | Pin 2 (COM) |
|----------|------------|------|---------------|------------|-------------|
| J2 | `J2 LUCI` | K1 | OUT1 | `GATE_LIGHT_NO` | `GATE_LIGHT_COM` |
| J3 | `J3 CANC. AUTO` | K2 | OUT2 | `AUTO_GATE_NO` | `AUTO_GATE_COM` |
| J4 | `J4 CANC. PED.` | K3 | OUT3 | `PED_GATE_NO` | `PED_GATE_COM` |
| J8 | `J8 AUX 1` | K5 | OUT7 | `AUX1_NO` | `AUX1_COM` |
| J9 | `J9 AUX 2` | K6 | OUT8 | `AUX2_NO` | `AUX2_COM` |

Colori: marrone su NO, blu su COM. Contatti asciutti, nessuna tensione presente sulla scheda: il
morsetto regge 250 V, la scheda no (ADR-006). J8 e J9 sono i due canali nuovi, liberi.

### J5, morsetto 2 vie, caldaia (relè K4)

| Pin | Net | Modalità A, OpenTherm | Modalità B, scatola a muro |
|-----|-----|-----------------------|----------------------------|
| 1 | `BOILER_NO` | un filo del doppino da X1M 3-4 della caldaia | ponticello verso J7.5 |
| 2 | `BOILER_COM` | l'altro filo del doppino | ponticello da J7.1 (`+5V`) |

Contatto pulito, solo bassa tensione. I fili di X2M 5-6 della caldaia (260 V in continua) **non**
vanno mai qui. In modalità C (modulo relè esterno) J5 resta **libero**, con i fili OpenTherm
direttamente su J10 o sul modulo.

### J6, morsetto 3 vie, sonda 1-Wire

| Pin | Net | Serigrafia | Colore filo |
|-----|-----|------------|-------------|
| 1 | `+3V3` | `3V3` | rosso |
| 2 | `GND` | `GND` | nero |
| 3 | `OW_PROT` (dopo R13) | `DATA` | giallo |

La sonda resta a 3,3 V (ADR-007), pull-up 4,7 kΩ (R12), 100 Ω in serie (R13) e TVS D6.

### J7, morsetto 6 vie, cavo di comando verso la scatola a muro

| Pin | Net | Serigrafia | Funzione | Colore |
|-----|-----|------------|----------|--------|
| 1 | `+5V` | `+5V` | alimentazione degli ingressi SSR (e in modalità B ponticello verso J5.2) | rosso |
| 2 | `GND` | `GND` | riferimento | nero |
| 3 | `CTL1` | `L1` | luce giardino A, chiusa a massa dal driver (OUT5) | giallo |
| 4 | `CTL2` | `L2` | luce giardino B, chiusa a massa dal driver (OUT6) | verde |
| 5 | libero sul PCB | `NC` | modalità B: `+5V` commutato da K4 verso la bobina del relè caldaia | bianco |
| 6 | libero sul PCB | `NC` | riserva | marrone |

J7.5 e J7.6 sul PCB non sono collegati a niente: servono solo come punti di serraggio per un filo
che arriva da un altro morsetto, ed è per questo che la serigrafia dice `NC` e non `CALD`. Nella
scatola a muro `+5V` va a `IN+` dei due SSR, `CTL1` e `CTL2` ai rispettivi `IN-`; in modalità B il
bianco va al `+` (A1) della bobina del relè caldaia e il nero (`GND`) al `-` (A2), passando per i
ponticelli dentro il case.

### J10, puntalini 1×3 passo 2,54, modulo relè esterno della caldaia (modalità C)

| Pin | Net | Serigrafia | Funzione |
|-----|-----|------------|----------|
| 1 | `+5V` | `+5V` | alimentazione del modulo, dopo F1 |
| 2 | `HEATING` | `CALD` | **segnale di comando, preso da `GPIO18` attraverso R9 (100 Ω)** |
| 3 | `GND` | `GND` | riferimento |

Il pin 2 **non** è il contatto di K4: segue `GPIO18`, cioè lo stesso segnale che eccita K4, con 100 Ω
in serie come protezione del pin e smorzamento sul cavetto. Un modulo relè a 5 V (tipo Arduino, con
optocomando) si collega con un cavetto Dupont a tre fili: il contatto del modulo va in serie ai due
fili della caldaia, e in questa modalità J5 resta libero. Corrente tipica del modulo: 60-80 mA.

**R9 non si monta di default.** Si salda solo se scegli questa modalità. Nelle modalità A e B R9 resta
vuota e J10 scollegato, così `GPIO18` comanda solo K4: se fosse montata, un modulo attivo basso
toglierebbe la caldaia al buio, cioè al contrario. Se monti R9, il modulo deve essere **attivo alto**
(ponticello su H dove c'è) e con ingresso compatibile con 3,3 V.

Il connettore è sul bordo sinistro, sotto J7, e il cavetto esce dal foro dedicato del case.

## Serigrafia

`PODEREBOT IO rev B`, la data, `SELV` sul lato superiore e `SELV - NIENTE 230 V` sul lato
inferiore, `PIN 1` sul connettore, il nome di ogni morsetto e dei singoli piedini (`NO`/`COM`,
`3V3`/`GND`/`DATA`, `+5V`/`GND`/`L1`/`L2`/`NC`/`NC`, `+5V`/`CALD`/`GND`), la sigla e il canale
di ogni relè (`K1 OUT1` … `K6 OUT8`), `U1`, `F1`, `PWR`, `R9 100`, `R1-R8 10k`. Testo alto 1,0 mm
con tratto 0,15 mm, niente serigrafia sopra le piazzole.

## Chiavi `appsettings.json` proposte

Nessuna modifica al codice in questa revisione: le chiavi nuove si aggiungono quando si cablano i
canali.

```jsonc
"Pins": {
  "GatesLight": 17,        // esistente
  "AutomaticGate": 22,     // esistente
  "PedestrianGate": 27,    // esistente
  "Heating": 18,           // esistente; comanda K4 e, tramite R9, J10.2
  "GardenLightA": 23,      // già cablato dalla rev A, ancora da aggiungere
  "GardenLightB": 24,      // già cablato dalla rev A, ancora da aggiungere
  "AuxRelay1": 25,         // nuovo in rev B: K5, J8
  "AuxRelay2": 12          // nuovo in rev B: K6, J9
}
```

`Pins:Heating` resta 18 in tutte e tre le modalità: cambia solo dove finisce il filo della caldaia.
