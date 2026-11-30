# PodereBot IO, revisione B

Scheda HAT per il Raspberry Pi 3 B+ del Podere 739: sei relè a contatto asciutto, la sonda 1-Wire,
il cavo di comando verso la scatola a muro e il comando della caldaia in tre modi diversi.

Questa cartella è autonoma. La revisione A (`hardware/kicad`, `hardware/fab`, `hardware/case`,
`hardware/docs`) resta com'è, sulla scrivania e nella storia git: qui dentro ci sono gli script, il
progetto KiCad, la fabbricazione e il case della revisione B, con i percorsi interni che scrivono
solo in `hardware/rev-b`.

## Cosa cambia rispetto alla revisione A

| | Revisione A | Revisione B | Perché |
|---|---|---|---|
| Relè | 4 × Finder 32.21 (20,9 × 10,6) | 6 × Finder 34.51 (28 × 5) | il 34.51 è spesso 5 mm invece di 10,6: sei relè occupano 38,1 mm di passo invece di 21,2 mm su due file, e hanno i contatti dorati |
| Canali del driver | 6 usati, 7 e 8 liberi | 8 su 8 | i due canali che il TBD62083APG aveva già dentro ora comandano K5 e K6 |
| Ingressi nuovi | - | GPIO25 (pin 22) e GPIO12 (pin 32) | servono gli ingressi dei canali 7 e 8, con il pull-down da 10 kΩ (R7, R8) |
| Morsetti | J2-J5 (2 vie), J6 (3 vie), J7 (6 vie) | più J8 e J9 (2 vie) | i contatti di K5 e K6 |
| Caldaia | K4 su J5, varianti A e B | K4 su J5 (A e B) più J10 a 3 piedini (C) | un modulo relè esterno si comanda da GPIO18 senza toccare la scheda |
| Carico minimo dei contatti | 500 mW (10 V / 5 mA) | 50 mW (5 V / 2 mA) | il 34.51.7.005.5010 ha i contatti AgNi dorati: ADR-016 chiuso |
| Serigrafia | sigle dei piedini solo su alcuni morsetti | funzione e piedini di ogni morsetto, canale di ogni relè, `PIN 1`, `SELV - NIENTE 230 V` | la scheda si monta e si collega leggendola |
| Dimensioni | 65 × 56 mm | 65 × 56 mm, fori M2,5 sul passo 58 × 49 | invariata |

Il resto è la revisione A: stesso connettore 2×20 sotto la scheda, stesso TBD62083APG (DIP-18,
pin-compatibile ULN2803A), stesso polifusibile da 1,1 A, stessa sonda a 3,3 V, stesso morsetto a 6 vie
verso la scatola a muro.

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
corrente resta sotto i 50 mA, e la resistenza smorza i rimbalzi sul cavo. Un modulo relè con ingresso
a transistor e pull-up proprio lavora bene con 3,3 V; un modulo con optoaccoppiatore a 5 V va
verificato, perché molti vogliono almeno 3,5 V sul `IN` (in quel caso si alimenta il `IN` dal `+5V`
del modulo e si usa il segnale come sink, oppure si mette un transistor).

**HEATING segue GPIO18**, cioè lo stesso pin che comanda K4, e per questo **R9 non si monta di
default**: nelle modalità A e B si lascia vuota e J10 scollegato, così `GPIO18` comanda solo K4. Se si
monta R9 e si collega un modulo attivo basso, la caldaia si accende quando il pin è basso, cioè
all'avvio e a caldaia spenta: il modulo deve essere attivo alto. In modalità C J5 resta libero.

## Scheda

- 65 × 56 mm, quattro fori M2,5 sul passo 58 × 49, connettore 2×20 femmina alto 8,5 mm sotto la
  scheda, come il template HAT.
- Quattro strati, 1,6 mm, 1 oz, HASL: GND su In1.Cu, +5V su In2.Cu, segnali su F.Cu e B.Cu.
- Piste 0,25 mm (0,5 mm sul tratto `+5V_PI` prima del fusibile), vie 0,6/0,3 mm.
- Sei relè in colonna a passo 6,35 mm sulla sinistra, driver U1 a sinistra, morsetti sui tre bordi
  utili: J2-J5 in basso, J6/J8/J9 a destra, J7 e J10 a sinistra.

Conto della corrente sul `+5V` (dopo F1 da 1,1 A hold):

| Voce | Corrente |
|---|---|
| 6 bobine 34.51 a 5 V (130 Ω) | 6 × 38,4 mA = 230 mA |
| LED di presenza (1 kΩ da 5 V) | 3 mA |
| modulo relè esterno su J10, se collegato | ~70 mA |
| ingressi degli SSR del giardino, dal cavo di J7 | ~20 mA |
| **totale peggiore** | **~325 mA** |

Con 4,75 V dal Pi, 0,04 V sul polifusibile e 0,13 V sul driver, alla bobina arrivano circa 4,58 V
contro i 3,5 V di aggancio: margine 1,08 V, meglio dei 0,68 V della revisione A.

## Come si rigenera

```powershell
$py = 'C:\Users\matteo\AppData\Local\Programs\KiCad\10.0\bin\python.exe'
pwsh hardware/rev-b/scripts/build.ps1 -Erc -Netlist   # schema e netlist
& $py hardware/rev-b/kicad/layout.py                  # posizionamento e serigrafia
& $py hardware/rev-b/kicad/route.py                   # piste
pwsh hardware/rev-b/scripts/build.ps1 -Drc -Gerbers -Svg -Step -Bom
```

`layout.py` e `route.py` sono deterministici: rilanciarli rifà la scheda uguale. Se serve spostare
qualcosa si cambia la tabella `PLACEMENT` in `layout.py`, non il PCB a mano.

## Verifiche fatte

| Controllo | Esito |
|---|---|
| ERC (`kicad-cli sch erc --severity-all`) | 0 violazioni (0 errori, 0 avvisi) |
| DRC (`--severity-error --schematic-parity`) | 0 errori, 0 collegamenti aperti, 0 problemi di parità |
| DRC completo (`--severity-all`) | 12 avvisi: 8 `lib_footprint_mismatch` sui morsetti MX126 (il footprint in scheda differisce dalla libreria per il triangolino del pin 1, che la serigrafia toglie) e 4 `silk_overlap` fra le sigle di J10 e il contorno di C1 |
| Serigrafia sopra piazzole | 0 testi sovrapposti a un pad |
| Angoli delle piste | solo 0, 45, 90, 135 gradi |
| Gerber e drill | 14 file in `fab/gerber/`, zip `fab/poderebot-io-revB.zip` |

I numeri misurati (angoli, distanze minime, piste e vie) stanno in fondo a questo file.

## Numeri misurati

Da `python hardware/rev-b/scripts/check_board.py`, sul PCB di questa revisione:

| Misura | Valore |
|---|---|
| Strati di rame | 4 |
| Contorno | 65,0 × 56,0 mm, fori M2,5 a (3,5;3,5), (61,5;3,5), (3,5;52,5), (61,5;52,5) |
| Piste | 212 segmenti: 0 gradi ×65, 45 ×37, 90 ×52, 135 ×58. Angoli fuori da 0/45/90/135: **0** |
| Angolo minimo fra due tratti che si toccano | 90,0 gradi (nessuno sotto i 90) |
| Uscite dai pad | 114, tutte perpendicolari, tratto diritto minimo oltre il pad **0,600 mm**, fuori regola 0 |
| Distanza minima pista-piazzola | **0,333 mm** (`/GPIO12` verso U1.11) |
| Distanza minima pista-piazzola verso il 2×20 | **0,283 mm** (`/GPIO18` verso J1.7), sotto i 0,3 solo qui, come previsto |
| Distanza minima pista-pista | **0,513 mm** (`/CTL2` e `/GPIO18`) |
| Distanza minima via-rame | **0,338 mm** (via `/GND` e pista `/OW_DATA`) |
| Larghezze | 0,25 mm ×207, 0,5 mm ×5 |
| Vie | 0,6 mm di diametro, 0,3 mm di foro, ×27 |
| Piste su B.Cu | 92 tratti, 444,7 mm |
| Net aperti dopo il routing | 0 |

Il routing arriva a zero net aperti al secondo o terzo tentativo: `route.py` riprova cambiando
l'ordine dei net (una passata golosa non basta su una scheda così piena) e tiene il risultato
migliore. È deterministico: rilanciato, rifà la stessa scheda.

## Collaudo sul prototipo

In ordine, con la scheda montata sul Pi e i carichi staccati:

1. **Ingombri.** Il driver, i relè, il fusibile, i morsetti e il connettore 2×20 entrano nei fori. Il
   connettore femmina si infila sul Pi con una spinta uniforme e non balla.
2. **Accensione senza carichi.** 5 V e 3,3 V regolari, consumo di riposo intorno ai 4 mA (solo il LED).
3. **Un canale alla volta.** Con un ponticello da `+3V3` all'ingresso del driver: il relè scatta,
   `NO`-`COM` chiude, la bobina ha almeno 4,5 V. Poi, con l'ingresso libero, il relè resta a riposo.
4. **Tutti e sei insieme.** Sei relè eccitati: il Pi resta su, il 5 V dopo F1 non scende sotto 4,8 V e
   i relè restano tirati. **Misurare la tensione su una bobina** e, dopo un'ora, la temperatura con un
   termometro a infrarossi.
5. **Avvio, riavvio e spegnimento.** Con i moduli esterni collegati: cancelli, caldaia e relè esterni
   restano nello stato sicuro in tutte e tre le fasi. In modalità C il relè del modulo deve essere
   spento all'avvio.
6. **J7 con i moduli.** `L1` e `L2` chiudono a massa: con l'SSR collegato, l'uscita si spegne.
7. **J10.** Con R9 saldata e il modulo attivo alto: comando alto = relè acceso, comando basso = spento.
8. **Sonda.** Con il cavo reale da 30 m e i relè che commutano, `/sys/bus/w1/devices/` resta stabile e
   `t=` non salta.

## Cosa non è stato verificato

- **Distanza fra i relè.** Finder raccomanda almeno 5 mm fra due relè montati sulla scheda, per il
  calore delle bobine. Qui il passo è 6,35 mm con corpo da 5,59 mm, quindi **0,76 mm d'aria** (misurata
  sull'ingombro reale, non 1,35). Con 0,19 W per bobina e la scheda dentro un case ventilato non
  dovrebbe essere un problema, ma la temperatura delle bobine dopo un'ora di sei relè eccitati va
  misurata al collaudo (F6): sotto 60-65 °C va bene, sopra si passa a relè ruotati o a stato solido.
- **Aggancio a freddo.** I 4,58 V calcolati sono a 25 °C con il Pi a 4,75 V. Sotto i 5 V di
  alimentazione o con la scheda a 60 °C il margine si riduce: da misurare sul banco.
- **Corrente nei contatti dei cancelli.** Serve il multimetro sull'impianto (ADR-016): i contatti
  dorati del 34.51 dichiarano 50 mW minimi, ma la corrente reale non è ancora stata misurata.
- **Modulo relè della modalità C.** Non è stato scelto né provato un modello: la tensione di soglia
  dell'ingresso va verificata sul modulo che si compra, perché molti vogliono 5 V sul pin `IN`.
- **Case.** Gli STL sono generati e controllati a vista, ma non stampati e provati sul Pi.

## Decisioni

**D1, relè Finder 34.51.7.005.5010 invece del 32.21.** Datasheet Finder serie 34 (II-2026): bobina
5 V codice 7.005 con aggancio 3,5 V, rilascio, 130 Ω, 38,4 mA; contatti 1 scambio 6 A / 250 V AC,
1500 VA in AC1; isolamento bobina-contatti 6 kV; corpo 28 × 5 mm, 11,5 mm sopra la scheda (misurato
sul modello 3D KiCad). La variante `.5010` ha i contatti **AgNi + Au** con carico minimo 50 mW
(5 V / 2 mA) invece dei 500 mW del 32.21: è la conseguenza principale, perché chiude ADR-016 sui
segnali deboli dei cancelli. Costa qualche millimetro in lunghezza e li recupera in larghezza.

**D2, sei relè a passo 6,35 mm.** 25 nodi della griglia di instradamento da 0,254 mm, quindi le
bobine restano allineate alle piste. Finder monta gli stessi relè a 6,2 mm nelle basi 93.xx
affiancate. Sotto i 5 mm raccomandati: vedi "Cosa non è stato verificato".

**D3, GPIO25 (pin 22) e GPIO12 (pin 32).** Sono dentro 9-27, hanno il pull-down di default
all'avvio, non sono UART, I2C o 1-Wire, non sono in `appsettings.json` né nel codice. GPIO12 è anche
`PCM_CLK`: se un domani si monta una scheda audio I2S su questo Pi, il canale K6 va spostato. GPIO25
non ha altri usi sul connettore.

**D4, J10 sul bordo sinistro, sotto J7.** Con sei relè e sette morsetti la scheda è piena: il bordo
inferiore è occupato da J2-J5 (fino a x 55,3), il destro da J6/J8/J9 (da x 55,6) e il superiore dal
2×20. Restava la striscia sinistra sotto J7, larga 6,3 mm e alta 10,8: un puntalino 1×3 da 2,54 mm
(3,63 × 8,71 mm di courtyard) ci sta. Per farlo stare C1 si è spostato di 3,3 mm a destra e 1,3 mm
in su.

**D5, quattro strati.** Con sei relè e otto segnali dal 2×20 a U1 due strati non bastano: le otto
piste da 0,25 mm con 0,3 mm di spazio chiedono 4,4 mm di corsia e fra J7 e U1 ce ne sono 3,5. Su due
strati il router (provato con cinque ordini diversi, poi con dieci) lasciava sempre almeno un net
aperto, il più delle volte `/GPIO12`. Allora GND va su In1.Cu, +5V su In2.Cu e B.Cu diventa una
seconda striscia di segnali: stesso ingombro, stesso spessore, costo JLCPCB più alto (4 strati invece
di 2) e una pista di ritorno pulita per tutto ciò che sta sopra il piano. Il `+5V` non è più
tracciato: lo porta la zona su In2, e i tre pad SMD che ci stanno sopra (C2, C3, R11) scendono con
una via.

**D6, R9 da 100 Ω su HEATING, non montata di default.** Costa un componente e toglie la possibilità di
bruciare il GPIO se il cavetto Dupont va a massa o a 5 V, che è l'incidente più probabile su un
connettore volante. Non si monta però di default: con R9 in sede, un modulo attivo basso accenderebbe
la caldaia quando il Pi tiene il pin basso, cioè all'avvio e a caldaia spenta. Si salda solo per la
modalità C, con un modulo attivo alto. Nelle modalità A e B R9 resta vuota, J10 scollegato e `GPIO18`
comanda solo K4.

**D8, J7.5 e J7.6 marcati `NC`.** Erano `CALD` e `RIS`, ma sul PCB non sono collegati a niente:
servono solo come punto di serraggio per il ponticello della modalità B. La vecchia scritta faceva
credere a un comando caldaia che lì non c'è. J10, che il segnale lo porta davvero, mantiene `CALD`.

**D9, serigrafia parlante.** Testo alto 1 mm, tratto 0,15 mm (limite JLCPCB), mai sopra una piazzola.
I nomi dei piedini stanno accanto al piedino, il nome del morsetto sopra o sotto, ogni relè porta
`Kx OUTy`, cioè il canale del driver che lo comanda. J10 ha le sigle ruotate di 90 gradi perché la
striscia fra i suoi pad e C1 è larga 1 mm.
