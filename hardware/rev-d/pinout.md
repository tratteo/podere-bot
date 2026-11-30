# Mappa dei pin, revisione D

Fonte di verità condivisa fra scheda e codice. Se cambia una riga qui, cambiano anche
`appsettings.json` e la serigrafia della scheda. Rispetto alla revisione C i pin del Raspberry, i
canali del driver e i collegamenti sono gli stessi; cambiano i nomi (serigrafia e net generici), la
posizione e l'orientamento di J6, J8 e J9.

La serigrafia dice che cos'è ogni morsetto, non a cosa serve nel podere. L'uso nel podere sta nella
colonna "Nel podere" delle tabelle qui sotto.

## Raspberry Pi 3 B+, connettore 40 pin

La scheda è un HAT completo (2×20), ma i pin usati sono diciassette. Con l'eccezione del 22 e del 32,
tutto sta nelle prime venti posizioni.

| Pin fisico | BCM | Funzione sulla scheda | Nel podere | Chiave `appsettings.json` | Net scheda | Morsetto |
|-----------:|----:|----------|------------|---------------------------|------------|----------|
| 1, 17 | - | 3V3 | | - | `+3V3` | J6.1 |
| 2, 4 | - | 5V | | - | `+5V_PI` → F1 → `+5V` | J7.1, J10.1 |
| 6, 9, 14, 20 | - | GND | | - | `GND` | J6.2, J7.2, J10.3 |
| 7 | 4 | 1-Wire data | sonda di temperatura | `OneWire:DevicesRoot` | `OW_DATA` | J6.3 |
| 11 | 17 | K1 | luci cancello | `Pins:GatesLight` | `GPIO17` → U1.1 (IN1) → K1 | J2 |
| 15 | 22 | K2 | cancello automatico | `Pins:AutomaticGate` | `GPIO22` → U1.2 (IN2) → K2 | J3 |
| 13 | 27 | K3 | cancello pedonale | `Pins:PedestrianGate` | `GPIO27` → U1.3 (IN3) → K3 | J4 |
| 12 | 18 | K4 e `SIG` | caldaia | `Pins:Heating` | `GPIO18` → U1.4 (IN4) → K4 **e** → R9 → `SIG` → J10.2 | J5, J10.2 |
| 16 | 23 | uscita OC1 | luci giardino A | `Pins:GardenLightA` (da aggiungere) | `GPIO23` → U1.5 (IN5) → `OC1` | J7.3 |
| 18 | 24 | uscita OC2 | luci giardino B | `Pins:GardenLightB` (da aggiungere) | `GPIO24` → U1.6 (IN6) → `OC2` | J7.4 |
| 22 | 25 | K5 | libero | `Pins:AuxRelay1` (da aggiungere) | `GPIO25` → U1.7 (IN7) → K5 | J8 |
| 32 | 12 | K6 | libero | `Pins:AuxRelay2` (da aggiungere) | `GPIO12` → U1.8 (IN8) → K6 | J9 |

Nessun canale del driver resta libero.

### Perché GPIO25 e GPIO12

Requisiti: pull-down di default all'avvio (quindi BCM 9…27, perché 0…8 hanno pull-up interni), non
UART (14, 15), non I2C (2, 3), non 1-Wire (4), non già usati in `appsettings.json` o nel codice.

- **GPIO25, pin 22**: libero, pull-down di default, nessuna funzione alternativa usata qui.
- **GPIO12, pin 32**: libero, pull-down di default, non UART/I2C/1-Wire. La sua funzione alternativa
  è `PWM0`, che la scheda non usa.
- Pin 21 (GPIO9) sarebbe stato più vicino a U1 nel layout, ma è `SPI0 MISO`: preferito GPIO12, e
  tenuto libero il gruppo SPI per un uso futuro.

`PCM_CLK` (I2S) è **GPIO18**, cioè K4 e `SIG`: se un giorno si montasse una scheda audio I2S sul
connettore da 40 pin, è quel canale che va spostato. La rev C attribuiva per errore `PCM_CLK` a GPIO12.

Con i pull-down interni dei BCM 9…27 e i 10 kΩ esterni (R1-R8) i relè sono a riposo anche prima che
il servizio parta: la bobina non può eccitarsi durante il boot.

## Connettori della scheda

Dove sono, sulla scheda da 80 × 60 (coordinate KiCad, origine nell'angolo in alto a sinistra della
scheda). L'ingresso dei fili di ogni morsetto guarda il bordo su cui sta.

| Connettore | Bordo | Posizione (ingombro) | Ingresso dei fili |
|---|---|---|---|
| J1, 2×20 | sotto la scheda | pad 1 a (23,37 ; 4,77), fila lungo x 23,37..71,63 | - |
| J2-J5, morsetti 2 vie | basso | x 21,86..33,45 / 34,05..45,64 / 45,99..57,58 / 57,93..69,51, y 47,72..56,62 | verso il basso |
| J6, 3 vie | destro | x 67,59..76,49, y 6,71..23,30; pad a x 72,14 | verso destra |
| J8, 2 vie | destro | x 67,59..76,49, y 23,90..35,49 | verso destra |
| J9, 2 vie | destro | x 67,59..76,49, y 35,84..47,43 | verso destra |
| J7, 6 vie | sinistro | x 0,22..9,12, y 7,07..38,66 | verso sinistra |
| J10, 1×3 | sinistro, sotto J7 | x 1,23..4,86, y 43,09..51,80 | dall'alto |

I relè sono in due colonne da tre: K1-K3 a sinistra (x 24,47..45,34) e K4-K6 a destra
(x 46,57..67,44), tre file a y 10,15..20,74, 22,85..33,44 e 35,81..46,40. La serigrafia dice
`K1 OUT1` … `K6 OUT8`, cioè il canale del driver che comanda ogni relè.

I pad di J6, J8 e J9 stanno a x 72,14, a sinistra dell'header PoE del Pi (x 74..79, y 7,1..12,1 sulla
scheda): le code saldate non scendono sui suoi piedini.

### J1, connettore Raspberry 2×20 femmina, corpo alto 8,5 mm

Sotto la scheda, entra sui 40 pin del Pi. Popolato tutto, cablati solo i pin della tabella sopra.
Serigrafia `PIN 1` sul pin 1. Con la base da 2,5 mm dei pin del Pi fa gli 11 mm dei distanziali.

### J2, J3, J4, J5, J8, J9: contatti dei relè, morsetti 2 vie passo 5,0 mm

| Morsetto | Serigrafia | Relè | Canale driver | Pin 1 (`NO`) | Pin 2 (`COM`) | Nel podere |
|----------|------------|------|---------------|------------|-------------|------------|
| J2 | `J2 K1` | K1 | OUT1 | `K1_NO` | `K1_COM` | luci cancello |
| J3 | `J3 K2` | K2 | OUT2 | `K2_NO` | `K2_COM` | cancello automatico, ingresso pulsante |
| J4 | `J4 K3` | K3 | OUT3 | `K3_NO` | `K3_COM` | cancello pedonale, ingresso pulsante |
| J5 | `J5 K4` | K4 | OUT4 | `K4_NO` | `K4_COM` | caldaia, modalità A o B (vedi sotto) |
| J8 | `J8 K5` | K5 | OUT7 | `K5_NO` | `K5_COM` | libero |
| J9 | `J9 K6` | K6 | OUT8 | `K6_NO` | `K6_COM` | libero |

Contatti asciutti, nessuna tensione presente sulla scheda: il morsetto regge 250 V, la scheda no
(ADR-006). Nei relè 32.21 il contatto è un solo NA fra i piedini 11 (comune) e 14 (contatto).
Carico minimo del contatto 10 V / 5 mA.

#### J5 nel podere, la caldaia

| Pin | Net | Modalità A, OpenTherm | Modalità B, scatola a muro |
|-----|-----|-----------------------|----------------------------|
| 1 | `K4_NO` | un filo del doppino da X1M 3-4 della caldaia | ponticello verso J7.5 |
| 2 | `K4_COM` | l'altro filo del doppino | ponticello da J7.1 (`+5V`) |

Contatto pulito, solo bassa tensione. I fili di X2M 5-6 della caldaia (260 V in continua) **non**
vanno mai qui. In modalità C (modulo relè esterno su J10) J5 resta **libero**.

### J6, morsetto 3 vie, bus 1-Wire

| Pin | Net | Serigrafia | Colore filo |
|-----|-----|------------|-------------|
| 1 | `+3V3` | `3V3` | rosso |
| 2 | `GND` | `GND` | nero |
| 3 | `OW_PROT` (dopo R13) | `DATA` | giallo |

Il bus resta a 3,3 V (ADR-007), pull-up 4,7 kΩ (R12), 100 Ω in serie (R13) e TVS D6. Nel podere ci va
la sonda DS18B20. Il piedino 1 è quello in basso: J6 è ruotato con l'ingresso dei fili verso il bordo
destro.

### J7, morsetto 6 vie, 5 V e uscite open collector

| Pin | Net | Serigrafia | Funzione | Nel podere | Colore |
|-----|-----|------------|----------|------------|--------|
| 1 | `+5V` | `+5V` | 5 V dopo F1 | alimentazione degli ingressi SSR (e in modalità B ponticello verso J5.2) | rosso |
| 2 | `GND` | `GND` | massa | riferimento | nero |
| 3 | `OC1` | `OC1` | uscita open collector OUT5: chiude a massa quando è attiva | luce giardino A | giallo |
| 4 | `OC2` | `OC2` | uscita open collector OUT6 | luce giardino B | verde |
| 5 | libero sul PCB | `LIB` | punto di serraggio | modalità B: `+5V` commutato da K4 verso la bobina del relè caldaia | bianco |
| 6 | libero sul PCB | `LIB` | punto di serraggio | riserva | marrone |

`OC` sta per open collector: l'uscita del driver non dà tensione, collega il filo a massa quando il
canale è acceso. Il carico va fra `+5V` e l'uscita, al massimo qualche decina di mA. Non va
alimentato da una tensione più alta: il comune dei diodi di ricircolo del driver (U1.10) è sul `+5V`,
quindi a uscita spenta una tensione esterna sopra i 5 V passerebbe dal diodo dentro il `+5V` della
scheda e del Pi. J7.5 e J7.6 sul PCB non sono collegati a niente (`LIB`, libero).

Nel podere, nella scatola a muro `+5V` va a `IN+` dei due SSR, `OC1` e `OC2` ai rispettivi `IN-`; in
modalità B il bianco va al `+` (A1) della bobina del relè caldaia e il nero (`GND`) al `-` (A2).

### J10, puntalini 1×3 passo 2,54, segnale per un modulo esterno

| Pin | Net | Serigrafia | Funzione |
|-----|-----|------------|----------|
| 1 | `+5V` | `+5V` | alimentazione del modulo, dopo F1 |
| 2 | `SIG` | `SIG` | **segnale logico a 3,3 V, preso da `GPIO18` attraverso R9 (100 Ω)** |
| 3 | `GND` | `GND` | riferimento |

Il pin 2 **non** è il contatto di K4: segue `GPIO18`, cioè lo stesso segnale che eccita K4, con 100 Ω
in serie come protezione del pin e smorzamento sul cavetto.

**R9 non si monta di default.** Si salda solo se si usa J10 (nel podere, la caldaia in modalità C,
con J5 libero). È marcata DNP nello schema e sul PCB, quindi BOM e assemblaggio la saltano. Se fosse
montata con un modulo attivo basso, il carico si accenderebbe a comando spento e durante il boot. Se
monti R9, il modulo deve essere **attivo alto** e con ingresso compatibile con 3,3 V.

## Serigrafia

`PODEREBOT IO rev D`, la data e `SELV - NIENTE 230 V` sul lato inferiore; `SELV` sul lato superiore
accanto a J10; `PIN 1` sul connettore; il nome di ogni morsetto sotto il corpo (`J2 K1` … `J5 K4`,
`J7 USCITE`) o in verticale fra il morsetto e il bordo destro (`J6 1-WIRE`, `J8 K5`, `J9 K6`) e
`J10 SEGNALE`; i piedini (`NO`/`COM`, `3V3`/`GND`/`DATA`, `+5V`/`GND`/`OC1`/`OC2`/`LIB`/`LIB`,
`+5V`/`SIG`/`GND`); la sigla e il canale di ogni relè (`K1 OUT1` … `K6 OUT8`); `U1`, `F1`, `C1`, `C2`,
`C3`, `C4`, `R9`, `R11`, `R12`, `R13`, `D6`, `PWR`, `R1-R8 10k` (sotto). Testo alto **1,2 mm** con
tratto 0,15 mm.

## Chiavi `appsettings.json` proposte

Nessuna modifica al codice in questa revisione: le chiavi nuove si aggiungono quando si cablano i
canali. Sono le stesse della revisione B e C.

```jsonc
"Pins": {
  "GatesLight": 17,        // esistente, K1 / J2
  "AutomaticGate": 22,     // esistente, K2 / J3
  "PedestrianGate": 27,    // esistente, K3 / J4
  "Heating": 18,           // esistente; comanda K4 / J5 e, tramite R9, SIG su J10.2
  "GardenLightA": 23,      // OC1 su J7.3, da aggiungere
  "GardenLightB": 24,      // OC2 su J7.4, da aggiungere
  "AuxRelay1": 25,         // K5 / J8
  "AuxRelay2": 12          // K6 / J9
}
```

`Pins:Heating` resta 18 in tutte e tre le modalità della caldaia: cambia solo dove finisce il filo.
