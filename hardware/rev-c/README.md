# PodereBot IO, revisione C

Scheda per il Raspberry Pi 3 B+ del Podere 739: sei relè a contatto asciutto, la sonda 1-Wire, il
cavo di comando verso la scatola a muro e il comando della caldaia in tre modi diversi. È la
revisione B con i relè economici: 80 × 60 mm per farci stare sei Finder **32.21** invece di sei
**34.51**, e due strati invece di quattro.

Questa cartella è autonoma. Le revisioni A (`hardware/kicad`, `hardware/fab`, `hardware/case`,
`hardware/docs`) e B (`hardware/rev-b`) restano come sono: qui dentro ci sono gli script, il progetto
KiCad, la fabbricazione e il case della revisione C, con i percorsi interni che scrivono solo in
`hardware/rev-c`.

## Perché una revisione C

| | Prezzo unitario | Sei pezzi |
|---|---|---|
| Finder 34.51.7.005.5010 (rev B) | circa 8,7 € | 52 € |
| Finder 32.21.7.005.4300 (rev A e rev C) | circa 4,5 € | 27 € |

Il 32.21 però è profondo 10,6 mm contro i 5 mm del 34.51: sei pezzi in una colonna a passo 6,35 su
65 × 56 non ci stanno. Da qui la scheda più grande, che costa qualcosa in FR4 e niente in componenti.

## Cosa cambia rispetto alla revisione B

| | Revisione B | Revisione C | Perché |
|---|---|---|---|
| Relè | 6 × Finder 34.51 (28 × 5 mm, 11,5 mm in alto) | 6 × Finder 32.21 (20,9 × 10,6 mm, 10,7 mm in alto) | 27 € invece di 52 € |
| Carico minimo dei contatti | 50 mW (5 V / 2 mA), contatti dorati | 500 mW (10 V / 5 mA), AgSnO2 | è il prezzo del relè economico: ADR-016 torna aperto, la corrente dei cancelli va misurata |
| Disposizione dei relè | una colonna di sei | due colonne da tre, 2,11 mm d'aria fra i corpi | il 32.21 è largo il doppio |
| Dimensioni | 65 × 56 mm | 80 × 60 mm | i 15 mm in più stanno tutti oltre il bordo micro-SD del Pi, i 4 mm in più oltre la fila dei morsetti |
| Strati | 4 (GND su In1.Cu, +5V su In2.Cu) | 2 (GND sul piano di B.Cu, +5V tracciato) | a due strati il routing chiude: 15 mm in più di larghezza aprono la corsia fra J7 e U1 |
| Serigrafia | testo alto 1,0 mm | testo alto 1,2 mm | c'è più spazio, e a 1,2 mm si legge senza piegarsi |

Il resto è identico alla revisione B: canali 7 e 8 del driver usati (K5, K6), J8 e J9 per i loro
contatti, R7 e R8 pull-down da 10 kΩ, J10 a tre piedini con R9 da 100 Ω non montata, J7 a sei vie con
i piedini 5 e 6 marcati `NC`, J6 sonda a 3,3 V, TBD62083APG (DIP-18, pin-compatibile ULN2803A),
polifusibile MF-R110, PESD3V3L1BA, connettore 2×20 femmina alto 8,5 mm montato sotto.

## La caldaia in tre modi

La caldaia Daikin D2CND028A1AB ha l'ingresso termostato X2M 5-6 a **260 V in continua** (misurato) e
l'ingresso OpenTherm X1M 3-4 a bassa tensione. Sulla scheda non entra nessuna delle due tensioni
direttamente: si sceglie **una** delle tre modalità, e le altre due si lasciano scollegate.

### A, OpenTherm diretto (preferita)

I due fili che oggi arrivano a X2M 5-6 si spostano su X1M 3-4 e finiscono su J5. K4 li chiude come
un termostato. Sul cavo restano circa 18 V, tutti sul contatto di K4.

| J5.1 (`BOILER_NO`) | J5.2 (`BOILER_COM`) |
|---|---|
| un filo del doppino OpenTherm | l'altro filo del doppino |

J7.5 e J7.6 restano liberi. Nessun ponticello.

### B, relè d'interfaccia nella scatola a muro

Se la caldaia resta su X2M 5-6, i fili a 260 V non arrivano alla scheda: nella scatola a muro c'è un
relè d'interfaccia con bobina a 5 V e K4 comanda la bobina.

| Ponticello | Da | A | Cosa porta |
|---|---|---|---|
| 1 | J7.1 (`+5V`) | J5.2 (`BOILER_COM`) | l'alimentazione della bobina |
| 2 | J5.1 (`BOILER_NO`) | J7.5 (morsetto libero sul PCB) | i 5 V commutati, che dal quinto conduttore del cavo vanno al `+` della bobina |
| filo del cavo | J7.2 (`GND`) | `-` della bobina | il ritorno |

J7.5 sul PCB non è collegato a niente: è solo un punto di serraggio. J10 resta libero.

### C, modulo relè esterno sul bordo

J10 porta fuori alimentazione e segnale per un modulo relè a 5 V qualsiasi (tipo Arduino, un canale).

| J10 | Net | Funzione |
|---|---|---|
| 1 | `+5V` | alimentazione del modulo, dopo il polifusibile F1 |
| 2 | `HEATING` | il segnale, che segue **GPIO18** attraverso R9 da 100 Ω, non il contatto di K4 |
| 3 | `GND` | riferimento |

Il segnale esce da un GPIO da 3,3 V attraverso 100 Ω in serie: se il cavetto va a massa o a 5 V la
corrente resta sotto i 50 mA, e la resistenza smorza i rimbalzi sul cavo. Un modulo con ingresso a
transistor e pull-up proprio lavora bene con 3,3 V; un modulo con optoaccoppiatore a 5 V va
verificato, perché molti vogliono almeno 3,5 V sul `IN`.

**HEATING segue GPIO18**, lo stesso pin che comanda K4, e per questo **R9 non si monta di default**:
nelle modalità A e B si lascia vuota e J10 scollegato, così `GPIO18` comanda solo K4. Se si monta R9 e
si collega un modulo attivo basso, la caldaia si accende quando il pin è basso, cioè all'avvio e a
caldaia spenta: il modulo deve essere attivo alto. In modalità C J5 resta libero. R9 è marcata DNP
nello schema e sul PCB, quindi la BOM e l'assemblaggio la saltano.

## Scheda

- 80 × 60 mm, 1,6 mm, **due strati**, 1 oz, HASL. Piano di massa su B.Cu, segnali e +5V su F.Cu e
  B.Cu.
- Quattro fori M2,5 sul passo **58 × 49**, alla stessa distanza dal pad 1 di J1 della revisione B:
  il pad 1 sta a (23,37 ; 4,77) e i fori a (18,5 ; 3,5), (76,5 ; 3,5), (18,5 ; 52,5),
  (76,5 ; 52,5), cioè −4,87 / −1,27 dal pad 1 come prima. La scheda si infila sul 2×20 del Pi come
  la rev B, senza cavo piatto.
- Il Pi sta a x 15..100: la scheda lo copre per 65 mm (Pi 0..65) e i 15 mm in più sono a sinistra,
  oltre il bordo micro-SD. I 4 mm in più sono davanti, oltre la fila dei morsetti, dalla parte
  opposta ai connettori micro-USB/HDMI.
- Piste 0,25 mm (0,5 mm su `+5V` e `+5V_PI`), vie 0,6/0,3 mm, spaziatura minima 0,3 mm.
- Sei relè in due colonne da tre a sinistra e al centro, driver U1 in verticale a sinistra, morsetti
  J2-J5 in basso, J6/J8/J9 in colonna sul bordo destro, J7 e J10 sul bordo sinistro.

Conto della corrente sul `+5V` (dopo F1 da 1,1 A hold):

| Voce | Corrente |
|---|---|
| 6 bobine 32.21 a 5 V (125 Ω) | 6 × 40 mA = 240 mA |
| LED di presenza (1 kΩ da 5 V) | 3 mA |
| modulo relè esterno su J10, se collegato | ~70 mA |
| ingressi degli SSR del giardino, dal cavo di J7 | ~20 mA |
| **totale peggiore** | **~333 mA** |

Con 4,75 V dal Pi, 0,04 V sul polifusibile e 0,13 V sul driver, alla bobina arrivano circa **4,58 V**
contro i **3,9 V** di aggancio: margine 0,68 V, cioè il 17 %. A 4,58 V la bobina da 125 Ω assorbe
36,6 mA invece di 40.

## Come si rigenera

```powershell
$py = 'C:\Users\matteo\AppData\Local\Programs\KiCad\10.0\bin\python.exe'
# schema: serve kicad-sch-api (vedi kicad/requirements.txt)
& hardware/rev-c/kicad/.venv/Scripts/python.exe hardware/rev-c/kicad/generate.py
python <skill bom>/scripts/edit_properties.py hardware/rev-c/kicad/poderebot-io.kicad_sch --updates hardware/rev-c/kicad/mpn.json
pwsh hardware/rev-c/scripts/build.ps1 -Erc -Netlist   # schema e netlist
& $py hardware/rev-c/kicad/layout.py                  # posizionamento e serigrafia
& $py hardware/rev-c/kicad/route.py                   # piste
pwsh hardware/rev-c/scripts/build.ps1 -Drc -Gerbers -Svg -Step -Bom
```

`layout.py` e `route.py` sono deterministici: rilanciarli sulla stessa scheda rifà lo stesso
tracciato (verificato con due esecuzioni consecutive: 311 piste e 67 vie entrambe le volte). Se serve
spostare qualcosa si cambia la tabella `PLACEMENT` in `layout.py`, non il PCB a mano.

## Verifiche fatte

| Controllo | Comando | Esito |
|---|---|---|
| ERC | `build.ps1 -Erc` | **0 violazioni** (0 errori, 0 avvisi) |
| DRC | `kicad-cli pcb drc --severity-error --schematic-parity` | **0 errori, 0 collegamenti aperti, 0 problemi di parità** |
| DRC completo | `--severity-all` | 30 avvisi: 22 `silk_overlap` (testi accanto ai contorni dei componenti) e 8 `lib_footprint_mismatch` sui morsetti MX126 (il footprint in scheda non ha il triangolino del pin 1, che la serigrafia toglie) |
| Piano di massa | `route.py` | 1 isola: B.Cu è tutto collegato |
| Angoli delle piste | `scripts/check_board.py` | solo 0, 45, 90, 135 gradi, 0 fuori regola |
| Uscite dai pad | `check_board.py` | 129 uscite, tutte perpendicolari, tratto diritto minimo oltre il pad 0,600 mm |
| Serigrafia sopra piazzole | DRC | 0 (nessun `silk_over_copper`) |
| Ingombri | `scripts/check_geometry.py` | 80,00 × 60,00 mm, fori 58 × 49, 2,11 mm d'aria minima fra i relè |
| Gerber e drill | `build.ps1 -Gerbers` | 12 file in `fab/gerber/`, zip `fab/poderebot-io-revC.zip` |

## Numeri misurati

Da `python hardware/rev-c/scripts/check_board.py` e `check_geometry.py`, sul PCB di questa revisione:

| Misura | Valore |
|---|---|
| Strati di rame | 2 |
| Contorno | 80,00 × 60,00 mm, fori M2,5 a (18,5;3,5), (76,5;3,5), (18,5;52,5), (76,5;52,5) |
| Pad 1 di J1 | (23,37 ; 4,77), cioè 15 mm a destra della rev B; fori − pad 1 identici alla rev B |
| Pi nella scheda | x 15..100 (la scheda finisce a 80): 5,0 mm di margine prima delle prese USB ed Ethernet, che cominciano a x 85 |
| Scheda oltre il Pi | 15 mm a sinistra, 4 mm davanti (dalla parte opposta a micro-USB/HDMI) |
| Aria fra i corpi dei relè | **2,11 mm** in verticale (K1/K2), **2,24 mm** fra le due colonne; il corpo è 20,87 × 10,59 |
| Piste | 311 segmenti: 0 gradi ×90, 45 ×64, 90 ×80, 135 ×77. Angoli fuori da 0/45/90/135: **0** |
| Angolo minimo fra due tratti che si toccano | 90,0 gradi (nessuno sotto i 90) |
| Uscite dai pad | 129, tutte perpendicolari, tratto diritto minimo oltre il pad **0,600 mm**, fuori regola 0 |
| Distanza minima pista-piazzola | **0,333 mm** (`/CTL1` verso U1.4) |
| Distanza minima pista-piazzola verso il 2×20 | **0,283 mm** (`/+3V3` verso J1.20), sotto i 0,3 solo qui come in rev B |
| Distanza minima pista-pista | **0,344 mm** (`/+3V3` e `/+5V_PI`) |
| Distanza minima via-rame | **0,334 mm** (via `/GPIO27` e pista `/+5V`) |
| Larghezze | 0,25 mm ×253, 0,5 mm ×58 |
| Vie | 0,6 mm di diametro, 0,3 mm di foro, ×67 |
| Piste su B.Cu | 82 tratti, 200,6 mm |
| Net aperti dopo il routing | 0 |

## Collaudo sul prototipo

In ordine, con la scheda montata sul Pi e i carichi staccati:

1. **Ingombri.** La scheda si infila sul 2×20 con una spinta uniforme e non balla; i quattro fori
   cadono sui distanziali. La sporgenza di 15 mm a sinistra non tocca la micro-SD del Pi.
2. **Accensione senza carichi.** 5 V e 3,3 V regolari, consumo di riposo intorno ai 4 mA (solo il LED).
3. **Un canale alla volta.** Con un ponticello da `+3V3` all'ingresso del driver: il relè scatta,
   `NO`-`COM` chiude, la bobina ha almeno 4,5 V. Poi, con l'ingresso libero, il relè resta a riposo.
4. **Tutti e sei insieme.** Sei relè eccitati: il Pi resta su, il 5 V dopo F1 non scende sotto 4,8 V e
   i relè restano tirati. **Misurare la tensione su una bobina** e, dopo un'ora, la temperatura con un
   termometro a infrarossi.
5. **Avvio, riavvio e spegnimento.** Cancelli, caldaia e relè esterni restano nello stato sicuro in
   tutte e tre le fasi. In modalità C il relè del modulo deve essere spento all'avvio.
6. **J7 con i moduli.** `L1` e `L2` chiudono a massa: con l'SSR collegato, l'uscita si spegne.
7. **J10.** Con R9 saldata e il modulo attivo alto: comando alto = relè acceso, comando basso = spento.
8. **Sonda.** Con il cavo reale da 30 m e i relè che commutano, `/sys/bus/w1/devices/` resta stabile e
   `t=` non salta.

## Cosa non è stato verificato

- **Distanza fra i relè.** Finder raccomanda almeno 5 mm fra due relè montati sulla scheda, per il
  calore delle bobine. Qui ci sono 2,11 mm in verticale e 2,24 mm fra le colonne: meno della rev B
  (0,76 mm) ma sempre sotto i 5. Con 0,2 W per bobina e la scheda dentro un case ventilato non
  dovrebbe essere un problema; la temperatura delle bobine dopo un'ora di sei relè eccitati va
  misurata al collaudo: sotto 60-65 °C va bene, sopra si passa a relè ruotati o a stato solido.
- **Carico minimo dei contatti.** Il 32.21 dichiara 10 V / 5 mA (500 mW) contro i 50 mW del 34.51
  dorato della rev B: sui segnali dei cancelli (14 V in alternata misurati, corrente da misurare)
  il margine è più stretto. ADR-016 torna aperto: serve il multimetro sull'impianto.
- **Aggancio a freddo.** I 4,58 V calcolati sono a 25 °C con il Pi a 4,75 V. Sotto i 5 V di
  alimentazione o con la scheda a 60 °C il margine si riduce: da misurare sul banco.
- **Modulo relè della modalità C.** Non è stato scelto né provato un modello: la tensione di soglia
  dell'ingresso va verificata sul modulo che si compra.
- **Case.** Gli STL sono generati, esportati senza errori di mesh e guardati in anteprima con
  `part="assembly"`, ma non stampati e provati sul Pi.
- **Riproducibilità del tracciato.** Il routing è deterministico a parità di scheda; rigenerando lo
  schema con `generate.py` cambiano gli UUID dei simboli e il tracciato può cambiare pur restando
  valido (stesse regole, stesso numero di net aperti).

## Decisioni

**D1, relè Finder 32.21.7.005.4300 invece del 34.51.7.005.5010.** Datasheet Finder serie 32
(XII-2025): bobina 5 V codice 7.005 con 125 Ω, 40 mA, aggancio 3,9 V, massimo 7,5 V; contatti 1 NO
6 A / 250 V AC, AgSnO2, carico minimo 10 V / 5 mA; corpo 20,9 × 10,6 mm, 10,7 mm sopra la scheda.
Costa 4,5 € contro 8,7 €: 27 € contro 52 € per sei pezzi. Il prezzo è il carico minimo dei contatti:
la rev B chiudeva ADR-016 con i contatti dorati del 34.51, la rev C lo riapre e la corrente reale dei
cancelli va misurata.

**D2, scheda 80 × 60 e Pi spostato di 15 mm.** Sei 32.21 in due colonne da tre chiedono 43,7 mm in
larghezza e 35,8 in altezza, più 9,8 per il driver e 8,9 per J7: 65 mm non bastano. I 15 mm in più
vanno tutti dal lato opposto alle prese USB ed Ethernet (oltre il bordo micro-SD), perché la scheda
non deve sporgere sopra prese alte 16 e 13,5 mm mentre la scheda sta a 11. I 4 mm in più vanno dalla
parte opposta ai connettori micro-USB/HDMI, cioè oltre la fila dei morsetti, e servono alla serigrafia
dei morsetti e ai fili. Fori e connettore 2×20 restano sulle stesse quote relative della rev B, così
la scheda si monta sul Pi con gli stessi distanziali e lo stesso case logico.

**D3, due colonne da tre con 2,11 mm d'aria.** Il passo in verticale è 12,8 mm (corpo 10,59) e le
colonne sono a 23,11 mm (corpo 20,87). Sotto i 5 mm raccomandati da Finder, come la rev B: vedi "Cosa
non è stato verificato".

**D4, due strati invece di quattro.** Con 15 mm in più la corsia fra J7 e U1 passa da 3,5 a 4,6 mm e
le otto piste di ingresso del driver ci stanno; in più B.Cu è libera sotto i relè, che non hanno piste
proprie. Il piano di massa su B.Cu tiene il ritorno pulito, il +5V si traccia a 0,5 mm (333 mA
peggiori, 0,04 V di caduta su 200 mm). Due strati costano meno di quattro e tolgono due laminazioni
dal preventivo JLCPCB.

**D5, la fascia del 2×20 su B.Cu costa.** Fra i due ordini di pad del 2×20 restano 0,24 mm di rame:
una pista orizzontale lì taglia il piano in strisce e chiude una tasca attorno a un pad di massa, che
il DRC segnala come collegamento aperto (visto: 2 isole). Nel router la fascia attorno ai pad del 2×20
costa 0,6 in più per passo su B.Cu (`HEADER_B_PENALTY`): le piste ci passano solo se non c'è
alternativa, e il piano resta **una** isola.

**D6, R9 da 100 Ω su HEATING, non montata di default.** Come la rev B: protegge il GPIO se il cavetto
Dupont va a massa o a 5 V, e non si monta perché un modulo attivo basso accenderebbe la caldaia
all'avvio. Il simbolo è marcato DNP nello schema e il footprint sul PCB, così BOM e assemblaggio la
saltano.

**D7, GPIO25 (pin 22) per K5 e GPIO12 (pin 32) per K6.** Come la rev B: pull-down di default
all'avvio, non UART/I2C/1-Wire, non usati da `appsettings.json`. GPIO12 è anche `PCM_CLK`: se un
domani si monta una scheda audio I2S, il canale K6 va spostato.

**D8, serigrafia a 1,2 mm.** Il limite JLCPCB è 1,0 mm di altezza e 0,15 di tratto; con 80 × 60 c'è
spazio per 1,2 mm, che si legge senza lente. Nome e piedini di ogni morsetto (`J3 CANC. AUTO` con
`NO`/`COM`), canale di ogni relè (`K1 OUT1` … `K6 OUT8`), `PIN 1`, `F1`, `C1`, `R9 100`, `R1-R8 10k`,
`SELV` sul davanti e `PODEREBOT IO rev C` con la data e `SELV - NIENTE 230 V` sul retro.
