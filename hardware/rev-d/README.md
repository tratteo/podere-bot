# PodereBot IO, revisione D

Scheda per il Raspberry Pi 3 B+: sei relè a contatto asciutto, un bus 1-Wire, due uscite open
collector con il loro 5 V su un morsetto a sei vie e un segnale logico su tre puntalini. Nel Podere
739 comanda cancelli, luci, caldaia e sonda di temperatura, ma la serigrafia non lo dice più: ogni
morsetto porta il nome di quello che è (il contatto di quale relè, il bus, le uscite), così le cinque
schede di un ordine servono anche ad altro. L'uso nel podere sta in `pinout.md`.

È la revisione C corretta dopo la revisione indipendente del 30 novembre 2026. Stesso schema, stessi
componenti, stesso contorno 80 × 60 mm a due strati.

Questa cartella è autonoma. Le revisioni A (`hardware/kicad`, `hardware/fab`, `hardware/case`,
`hardware/docs`), B (`hardware/rev-b`) e C (`hardware/rev-c`) restano come sono: qui dentro ci sono
gli script, il progetto KiCad, la fabbricazione e il case della revisione D, con i percorsi interni che
scrivono solo in `hardware/rev-d`.

## Cosa cambia rispetto alla revisione C

| Problema della rev C | Correzione nella rev D |
|---|---|
| J6, J8 e J9 avevano l'ingresso dei fili rivolto verso i relè, a 2,4 mm dai loro corpi: il filo non entrava | ruotati di 180 gradi: l'ingresso guarda il bordo destro, come J7 guarda il sinistro e J2-J5 il bordo davanti |
| il piedino 1 di J6 cadeva sopra l'header PoE del Pi, con mezzo millimetro d'aria o niente fra la sua coda saldata e i piedini PoE | i pad della colonna destra stanno a x 72,14, fuori dall'area PoE (x 74..79, y 7,1..12,1 sulla scheda); `check_geometry.py` lo controlla |
| per fare posto alla colonna girata | la colonna destra dei relè è 1,0 mm più a sinistra: fra le due colonne restano 1,23 mm d'aria invece di 2,24 |
| `fab/bom.csv` metteva R13 sulla stessa riga di R9, marcata DNP: chi montava dalla BOM saltava R13 e la sonda restava scollegata | `build.ps1` raggruppa anche per DNP: R9 ha una riga sua, R13 sta con i pezzi da montare |
| `fab/cpl.csv` conteneva R9 | il file di posizionamento esclude i componenti DNP |
| serigrafia con l'uso nel podere (`J2 LUCI`, `J5 CALDAIA`, `CALD`, `L1`...) | serigrafia generica, vedi sotto |
| scritte sovrapposte: `R12 4.7k`/`R13 100`/`D6`, `GND` di J10 con `C1`, nome e piedini di J6 | solo le sigle sui passivi (i valori sono nella BOM), `C1` a destra del condensatore, nomi e piedini della colonna destra su due righe separate |
| `NC` su J7.5 e J7.6 si leggeva "normalmente chiuso" | `LIB`, cioè libero: morsetti senza collegamento sul PCB |
| case: 2,7 mm fra J7 e la parete, i fili con puntalino non piegavano | 11,5 mm in più a sinistra: 14 mm fra la faccia di J7 e la parete |
| case: con un Dupont su J10 (circa 16,5 mm) il coperchio a 15 mm non chiudeva | distanziali alti da 20 mm invece di 15: il coperchio sale di 5 mm |
| README: 5 mm di margine dalle prese del Pi, i 4 mm in più "dalla parte opposta a micro-USB/HDMI", GPIO12 = `PCM_CLK` | 0,6 mm dalla presa Ethernet; i 4 mm in più sono dal lato di micro-USB e HDMI; `PCM_CLK` è GPIO18 (vedi D7) |
| una pista (GPIO18 nella rev C) passava a 1,82 mm dal centro del foro in alto a sinistra, sotto il distanziale metallico: la separava solo la vernice | `route.py` non posa piste né vie entro 3 mm dal centro dei quattro fori, su tutti e due gli strati (D11); `check_geometry.py` lo controlla |
| case: 0,6 mm di plastica fra il taglio delle USB e la feritoia dei cavi | costola di 2 mm |

Anche i net dello schema hanno nomi generici: `K1_NO`/`K1_COM` … `K6_NO`/`K6_COM` al posto di
`GATE_LIGHT_*`, `AUTO_GATE_*`, `PED_GATE_*`, `BOILER_*`, `AUX1_*`, `AUX2_*`; `OC1`/`OC2` al posto di
`CTL1`/`CTL2`; `SIG` al posto di `HEATING`. I collegamenti sono identici alla rev C.

## Serigrafia

| Dove | Scritta | Che cos'è |
|---|---|---|
| J2, J3, J4, J5 (bordo davanti) | `J2 K1` … `J5 K4`, piedini `NO` e `COM` | contatto normalmente aperto del relè K1 … K4 |
| J8, J9 (bordo destro) | `J8 K5`, `J9 K6`, piedini `NO` e `COM` | contatto normalmente aperto di K5 e K6 |
| J6 (bordo destro) | `J6 1-WIRE`, piedini `3V3`, `GND`, `DATA` | bus 1-Wire a 3,3 V con pull-up e protezione |
| J7 (bordo sinistro) | `J7 USCITE`, piedini `+5V`, `GND`, `OC1`, `OC2`, `LIB`, `LIB` | 5 V protetto da F1, massa, due uscite open collector (chiudono a massa quando attive), due morsetti liberi |
| J10 (bordo sinistro) | `J10 SEGNALE`, piedini `+5V`, `SIG`, `GND` | segnale logico a 3,3 V che segue GPIO18 attraverso R9 (non montata di default) |
| relè | `K1 OUT1` … `K6 OUT8` | sigla del relè e uscita del driver che lo comanda |
| componenti | `U1`, `F1`, `C1`…`C4`, `R9`, `R11`, `R12`, `R13`, `D6`, `PWR`, `PIN 1` | solo le sigle |
| lato inferiore | `PODEREBOT IO rev D`, la data, `SELV - NIENTE 230 V`, `R1-R8 10k` | |

`SELV` resta: la scheda porta solo bassa tensione, qualunque sia l'uso.

## La caldaia in tre modi

Nel podere K4 (J5) o il segnale di J10 comandano la caldaia Daikin D2CND028A1AB. Il suo ingresso
termostato X2M 5-6 è a **260 V in continua** (misurato), l'ingresso OpenTherm X1M 3-4 a bassa tensione.
Sulla scheda non entra nessuna delle due tensioni direttamente: si sceglie **una** delle tre modalità,
e le altre due si lasciano scollegate.

### A, OpenTherm diretto (preferita)

I due fili che oggi arrivano a X2M 5-6 si spostano su X1M 3-4 e finiscono su J5. K4 li chiude come
un termostato. Sul cavo restano circa 18 V, tutti sul contatto di K4: sopra il carico minimo del
32.21 (10 V / 5 mA).

| J5.1 (`K4_NO`) | J5.2 (`K4_COM`) |
|---|---|
| un filo del doppino OpenTherm | l'altro filo del doppino |

J7.5 e J7.6 restano liberi. Nessun ponticello.

### B, relè d'interfaccia nella scatola a muro

Se la caldaia resta su X2M 5-6, i fili a 260 V non arrivano alla scheda: nella scatola a muro c'è un
relè d'interfaccia con bobina a 5 V e K4 comanda la bobina.

| Ponticello | Da | A | Cosa porta |
|---|---|---|---|
| 1 | J7.1 (`+5V`) | J5.2 (`K4_COM`) | l'alimentazione della bobina |
| 2 | J5.1 (`K4_NO`) | J7.5 (`LIB`, libero sul PCB) | i 5 V commutati, che dal quinto conduttore del cavo vanno al `+` della bobina |
| filo del cavo | J7.2 (`GND`) | `-` della bobina | il ritorno |

**Limite:** qui K4 commuta 5 V, sotto i 10 V del carico minimo dichiarato per il contatto AgSnO2 del
32.21. Il contatto funziona, ma su anni può diventare incerto per la pellicola di ossido che i 5 V non
rompono. Per questo la modalità A resta la preferita; in B conviene un relè d'interfaccia con bobina
che assorba almeno 5 mA (praticamente tutti) e un controllo periodico.

### C, modulo relè esterno

J10 porta fuori alimentazione e segnale per un modulo relè a 5 V qualsiasi (tipo Arduino, un canale).

| J10 | Net | Funzione |
|---|---|---|
| 1 | `+5V` | alimentazione del modulo, dopo il polifusibile F1 |
| 2 | `SIG` | il segnale, che segue **GPIO18** attraverso R9 da 100 Ω, non il contatto di K4 |
| 3 | `GND` | riferimento |

Il segnale esce da un GPIO da 3,3 V attraverso 100 Ω in serie: se il cavetto va a massa o a 5 V la
corrente resta sotto i 50 mA, e la resistenza smorza i rimbalzi sul cavo. Un modulo con ingresso a
transistor e pull-up proprio lavora bene con 3,3 V; un modulo con optoaccoppiatore a 5 V va
verificato, perché molti vogliono almeno 3,5 V sul `IN`.

**SIG segue GPIO18**, lo stesso pin che comanda K4, e per questo **R9 non si monta di default**: nelle
modalità A e B si lascia vuota e J10 scollegato, così `GPIO18` comanda solo K4. Se si monta R9 e si
collega un modulo attivo basso, il carico si accende quando il pin è basso, cioè all'avvio e a
comando spento: il modulo deve essere attivo alto. In modalità C J5 resta libero.

## Scheda

- 80 × 60 mm, 1,6 mm, **due strati**, 1 oz, HASL. Piano di massa su B.Cu, segnali e +5V su F.Cu e
  B.Cu.
- Quattro fori M2,5 sul passo **58 × 49**, alla stessa distanza dal pad 1 di J1 della revisione B:
  il pad 1 sta a (23,37 ; 4,77) e i fori a (18,5 ; 3,5), (76,5 ; 3,5), (18,5 ; 52,5),
  (76,5 ; 52,5), cioè −4,87 / −1,27 dal pad 1 come prima.
- Il Pi sta a x 15..100: la scheda lo copre per 65 mm (Pi 0..65), cioè finisce **0,6 mm** prima
  della presa Ethernet (Pi x 65,6; le USB cominciano a 70). I 15 mm in più sono a sinistra, oltre il
  bordo micro-SD; i 4 mm in più sono davanti, **oltre il lato del Pi con micro-USB e HDMI**.
- Piste 0,25 mm (0,5 mm su `+5V` e `+5V_PI`), vie 0,6/0,3 mm, spaziatura minima 0,3 mm.
- Sei relè in due colonne da tre al centro, driver U1 in verticale a sinistra, morsetti J2-J5 in
  basso, J6/J8/J9 in colonna sul bordo destro, J7 e J10 sul bordo sinistro. Ogni morsetto ha
  l'ingresso dei fili verso il suo bordo.

Conto della corrente sul `+5V` (dopo F1 da 1,1 A hold):

| Voce | Corrente |
|---|---|
| 6 bobine 32.21 a 5 V (125 Ω) | 6 × 40 mA = 240 mA |
| LED di presenza (1 kΩ da 5 V) | 3 mA |
| modulo relè esterno su J10, se collegato | ~70 mA |
| ingressi degli SSR, dal cavo di J7 | ~20 mA |
| **totale peggiore** | **~333 mA** |

Con 4,75 V dal Pi, 0,04 V sul polifusibile e 0,13 V sul driver, alla bobina arrivano circa **4,58 V**
contro i **3,9 V** di aggancio: margine 0,68 V, cioè il 17 %.

## Come si rigenera

```powershell
$py = 'C:\Users\matteo\AppData\Local\Programs\KiCad\10.0\bin\python.exe'
# schema: serve kicad-sch-api (vedi kicad/requirements.txt)
& hardware/rev-d/kicad/.venv/Scripts/python.exe hardware/rev-d/kicad/generate.py
python <skill bom>/scripts/edit_properties.py hardware/rev-d/kicad/poderebot-io.kicad_sch --updates hardware/rev-d/kicad/mpn.json
pwsh hardware/rev-d/scripts/build.ps1 -Erc -Netlist   # schema e netlist
& $py hardware/rev-d/kicad/layout.py                  # posizionamento e serigrafia
& $py hardware/rev-d/kicad/route.py                   # piste
pwsh hardware/rev-d/scripts/build.ps1 -Drc -Gerbers -Svg -Step -Bom
```

Lo schema della rev D non è stato rigenerato con `generate.py`: è lo schema della rev C con valori,
net e cartiglio rinominati sul file, così UUID e campi d'acquisto restano quelli verificati.
`generate.py` porta gli stessi nomi e rifarebbe lo stesso schema con UUID nuovi.

`layout.py` e `route.py` sono deterministici. Se serve spostare qualcosa si cambia la tabella
`PLACEMENT` in `layout.py`, non il PCB a mano.

## Verifiche fatte

| Controllo | Comando | Esito |
|---|---|---|
| ERC | `build.ps1 -Erc` | **0 violazioni** (0 errori, 0 avvisi) |
| DRC | `kicad-cli pcb drc --severity-error --schematic-parity` | **0 errori, 0 collegamenti aperti, 0 problemi di parità** |
| DRC completo | `--severity-all` | 21 avvisi: 13 `silk_overlap` (`NO`/`COM` e `F1` accanto ai contorni dei componenti) e 8 `lib_footprint_mismatch` sui morsetti MX126 (il footprint in scheda non ha il triangolino del pin 1, che la serigrafia toglie) |
| Piano di massa | `route.py` | 1 isola: B.Cu è tutto collegato |
| Angoli delle piste | `scripts/check_board.py` | solo 0, 45, 90, 135 gradi, 0 fuori regola |
| Uscite dai pad | `check_board.py` | 129 uscite, tutte perpendicolari, tratto diritto minimo oltre il pad 0,600 mm |
| Header PoE | `scripts/check_geometry.py` | nessun pad passante sopra l'area PoE (sulla rev C trova J6.1) |
| Distanziali | `check_geometry.py` | rame tracciato più vicino a un foro di fissaggio: 3,10 mm dal centro (minimo 3,0; sulla rev C 1,82) |
| Ingombri | `check_geometry.py` | 80,00 × 60,00 mm, fori 58 × 49, 1,23 mm d'aria minima fra i relè, nessun ingombro fuori contorno |
| BOM | `build.ps1 -Bom` | R9 su una riga sua con `DNP`, R13 fra i pezzi da montare |
| Gerber e drill | `build.ps1 -Gerbers`, `scripts/check_gerber.py` | contorno 80 × 60, 4 fori NPTH da 2,7; lo zip `fab/poderebot-io-revD.zip` contiene i 9 file che servono, senza le mappe dei fori (`*-drl_map.gbr`), che stanno fuori dal contorno e facevano leggere a JLCPCB 80 × 70 |
| Case | OpenSCAD | `tray.stl` e `lid.stl` esportati come solidi chiusi (`Simple: yes`) |

## Numeri misurati

| Misura | Valore |
|---|---|
| Strati di rame | 2 |
| Contorno | 80,00 × 60,00 mm, fori M2,5 a (18,5;3,5), (76,5;3,5), (18,5;52,5), (76,5;52,5) |
| Pad 1 di J1 | (23,37 ; 4,77); fori − pad 1 identici alla rev B |
| Pi nella scheda | x 15..100 (la scheda finisce a 80): 0,6 mm prima della presa Ethernet |
| Scheda oltre il Pi | 15 mm a sinistra, 4 mm davanti (lato micro-USB/HDMI) |
| Colonna destra dei morsetti | pad a x 72,14; J6 y 6,71..23,30, J8 23,90..35,49, J9 35,84..47,43 (ingombri) |
| Aria fra i corpi dei relè | **2,11 mm** in verticale, **1,23 mm** fra le due colonne; il corpo è 20,87 × 10,59 |
| Piste | 319 segmenti: 0 gradi ×92, 45 ×60, 90 ×90, 135 ×77. Angoli fuori da 0/45/90/135: **0** |
| Angolo minimo fra due tratti che si toccano | 90,0 gradi (nessuno sotto i 90) |
| Uscite dai pad | 129, tutte perpendicolari, tratto diritto minimo oltre il pad **0,600 mm** |
| Distanza minima pista-piazzola | **0,333 mm** (`/GPIO18` verso U1.3) |
| Distanza minima pista-piazzola verso il 2×20 | **0,283 mm** (`/+3V3` verso J1.11), sotto i 0,3 solo qui come in rev B e C |
| Distanza minima pista-pista | **0,344 mm** (`/+3V3` e `/+5V_PI`) |
| Distanza minima via-rame | **0,334 mm** (via `/GPIO17` e pista `/+5V`) |
| Rame tracciato e fori di fissaggio | **3,10 mm** dal centro del foro (`/GPIO18`, foro in alto a sinistra) |
| Larghezze | 0,25 mm ×260, 0,5 mm ×59 |
| Vie | 0,6 mm di diametro, 0,3 mm di foro, ×68 |
| Piste su B.Cu | 83 tratti, 231,7 mm |
| Net aperti dopo il routing | 0 |

## Ordine dei componenti

`fab/ordine.md` è il piano d'ordine: pezzi, prezzi, giacenze e link, letti sui cataloghi il 30
novembre 2026. Servono **tre siti**: LCSC copre 13 voci su 15, i relè Finder li ha Cariati, il
connettore femmina 2x20 c'è su Amazon. Il conto dei componenti disponibili subito è **48,20 €**
(comprende 5 connettori 2x20 al prezzo di uno). `fab/ordine.xlsx` è lo stesso elenco con le colonne
dello stato (`da ordinare`, `ordinato`, `ricevuto`): la fonte è `fab/ordine.json`, e
`python hardware/rev-d/fab/ordine.py` rigenera markdown e foglio insieme. Per il montaggio da JLCPCB ci sono `fab/jlcpcb/bom-*.csv` e `fab/jlcpcb/cpl-*.csv`, con i codici LCSC già scritti.

## Collaudo sul prototipo

In ordine, con la scheda montata sul Pi e i carichi staccati:

1. **Ingombri.** La scheda si infila sul 2×20 con una spinta uniforme e non balla; i quattro fori
   cadono sui distanziali. Nessuna coda saldata della colonna destra tocca l'header PoE o la presa
   Ethernet del Pi.
2. **Accensione senza carichi.** 5 V e 3,3 V regolari, consumo di riposo intorno ai 4 mA (solo il LED).
3. **Un canale alla volta.** Con un ponticello da `+3V3` all'ingresso del driver: il relè scatta,
   `NO`-`COM` chiude, la bobina ha almeno 4,5 V. Poi, con l'ingresso libero, il relè resta a riposo.
4. **Tutti e sei insieme.** Sei relè eccitati: il Pi resta su, il 5 V dopo F1 non scende sotto 4,8 V e
   i relè restano tirati. **Misurare la tensione su una bobina** e, dopo un'ora, la temperatura con un
   termometro a infrarossi.
5. **Avvio, riavvio e spegnimento.** Tutti i relè e il segnale di J10 restano spenti in tutte e tre le
   fasi.
6. **J7.** `OC1` e `OC2` chiudono a massa: con un SSR fra `+5V` e l'uscita, l'SSR si accende quando
   il canale è attivo.
7. **J10.** Con R9 saldata e un modulo attivo alto: comando alto = relè acceso, comando basso = spento.
8. **1-Wire.** Con il cavo reale e i relè che commutano, `/sys/bus/w1/devices/` resta stabile e `t=`
   non salta.

## Cosa non è stato verificato

- **Distanza fra i relè.** Finder raccomanda almeno 5 mm fra due relè montati sulla scheda, per il
  calore delle bobine. Qui ci sono 2,11 mm in verticale e 1,23 mm fra le colonne. Con 0,2 W per bobina
  e la scheda dentro un case ventilato non dovrebbe essere un problema; la temperatura delle bobine
  dopo un'ora di sei relè eccitati va misurata al collaudo: sotto 60-65 °C va bene, sopra si passa a
  relè ruotati o a stato solido.
- **Carico minimo dei contatti.** Il 32.21 dichiara 10 V / 5 mA: sui segnali dei cancelli (14 V in
  alternata misurati, corrente da misurare) il margine è stretto, e la modalità B della caldaia (5 V)
  è sotto il minimo. ADR-016 resta aperto: serve il multimetro sull'impianto.
- **Aggancio a freddo.** I 4,58 V calcolati sono a 25 °C con il Pi a 4,75 V: da misurare sul banco.
- **Header PoE.** La posizione dell'area PoE viene dal template HAT di KiCad, non da una misura sul
  Pi: i pad della colonna destra ne stanno fuori di 0,46 mm, e il piedino PoE più vicino dovrebbe
  essere a circa 3 mm (stima, non misurato). Da guardare al primo montaggio.
- **Modulo relè della modalità C.** Non è stato scelto né provato un modello: la tensione di soglia
  dell'ingresso va verificata sul modulo che si compra.
- **Case.** Gli STL sono generati, esportati senza errori di mesh e guardati in anteprima con
  `part="assembly"`, ma non stampati e provati sul Pi. Le finestre di HDMI (22 × 12) e micro-USB
  (12 × 8) vanno provate con le spine vere: il bordo del Pi sta 8 mm dentro la parete.

## Decisioni

**D1, relè Finder 32.21.7.005.4300.** Come la rev C. Datasheet Finder serie 32 (XII-2025): bobina 5 V
codice 7.005 con 125 Ω, 40 mA, aggancio 3,9 V, massimo 7,5 V; contatti 1 NO 6 A / 250 V AC, AgSnO2,
carico minimo 10 V / 5 mA; corpo 20,9 × 10,6 mm, 10,7 mm sopra la scheda. Costa 4,5 € contro gli 8,7 €
del 34.51.

**D2, scheda 80 × 60 e Pi spostato di 15 mm.** Come la rev C. I 15 mm in più stanno oltre il bordo
micro-SD, perché la scheda non deve sporgere sopra prese alte 16 e 13,5 mm mentre sta a 11. I 4 mm in
più stanno oltre il lato del Pi con micro-USB e HDMI e servono alla fila dei morsetti J2-J5 e alla loro
serigrafia. Fori e connettore 2×20 restano sulle stesse quote relative della rev B.

**D3, due colonne da tre.** Passo verticale 12,70 e 12,96 mm (2,11 e 2,37 mm d'aria: `layout.py` chiede 12,8 e porta ogni relè sulla griglia da 0,254), colonne a 22,10 mm (1,23 mm
d'aria). La colonna destra si è spostata di 1,0 mm rispetto alla rev C per fare posto alla colonna dei
morsetti girati: 1,23 mm bastano per la pista del +5V che scende fra le colonne: fra i pad dei due relè affacciati
restano 2,3 mm di vetronite.

**D4, due strati.** Come la rev C: piano di massa su B.Cu, +5V tracciato a 0,5 mm.

**D5, la fascia del 2×20 su B.Cu costa.** Come la rev C (`HEADER_B_PENALTY` in `route.py`): il piano
di massa resta **una** isola.

**D6, R9 da 100 Ω su SIG, non montata di default.** Come la rev C. Marcata DNP nello schema e sul PCB;
dalla rev D la BOM le dà una riga sua e il file di posizionamento la esclude.

**D7, GPIO25 (pin 22) per K5 e GPIO12 (pin 32) per K6.** Pull-down di default all'avvio, non
UART/I2C/1-Wire, non usati da `appsettings.json`. GPIO12 ha come funzione alternativa `PWM0`. La
funzione `PCM_CLK` (I2S) sta invece su **GPIO18**, cioè K4 e `SIG`: se un domani si monta una scheda
audio I2S sul 40 pin, è quel canale che va in conflitto. La rev C diceva il contrario.

**D8, serigrafia a 1,2 mm e generica.** Il limite JLCPCB è 1,0 mm di altezza e 0,15 di tratto; a
1,2 mm si legge senza lente. Ogni morsetto porta il nome di quello che è, non dell'uso: la stessa
scheda può comandare altri carichi a bassa tensione.

**D9, morsetti con l'ingresso verso il bordo.** J7 a 270 gradi (fili da sinistra), J2-J5 a 0 (fili
dal davanti), J6/J8/J9 a 90 (fili da destra). La rev C aveva la colonna destra a 270 come J7, cioè con
i fili verso i relè.

**D10, colonna destra a x 72,14.** Più a destra i pad cadrebbero sopra l'header PoE del Pi; più a
sinistra la colonna toccherebbe i relè. In verticale la colonna sta fra il foro in alto a destra
(ingombro fino a y 6,5) e J5 (da y 47,72): J6, J8 e J9 occupano 6,71..47,43 con 0,35-0,60 mm fra
un morsetto e l'altro.

**D11, niente rame tracciato sotto i distanziali.** I distanziali M2,5 sono esagoni metallici da 5 mm,
2,89 mm dal centro allo spigolo, sopra e sotto la scheda. `route.py` tiene il bordo di ogni pista e
di ogni via ad almeno 3,0 mm dal centro dei quattro fori, su F.Cu e su B.Cu. Il piano di massa può
arrivare più vicino: i fori di fissaggio del Pi hanno l'anello collegato a massa (a memoria, da
guardare sul Pi), quindi un contatto fra piano e distanziale non fa danni.
