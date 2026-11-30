# Decisioni di progetto

Ogni voce è una scelta con la sua motivazione. Se una viene ribaltata, si riscrive qui e si riportano
le conseguenze nei documenti collegati.

## ADR-001: il 230 V sta fuori dal case del Pi

La scheda nuova è a bassissima tensione; i due circuiti delle luci del giardino vivono in una scatola
a muro separata, comandata da un cavo a 5 V.

Motivo: una scheda con la rete dentro sarebbe più compatta ma imporrebbe distanze, slot di
isolamento e materiale adeguato su un PCB da 65 mm, trasformerebbe il case stampato in un problema di
sicurezza e sposterebbe la responsabilità dell'impianto su un oggetto fatto in casa.

Conseguenza: un componente in più (la scatola a muro), quattro fili in più, e un confine netto che
vale anche come confine di responsabilità.

## ADR-002: relè elettromeccanici saldati, pilotati da ULN2803A

Motivo: i tre comandi dei cancelli e quello della caldaia sono contatti asciutti, e un relè
meccanico è il componente giusto. L'ULN2803A mette insieme otto Darlington, le resistenze di base e i
diodi di ricircolo in un DIP-18 da saldare, al posto di sette transistor, sette diodi e quattordici
resistenze.

Conseguenza: l'ULN inverte (ingresso alto, uscita a massa), che è esattamente il comportamento
attivo alto già usato dal codice. Serve un pull-down da 10 kΩ per canale per lo stato sicuro a Pi
spento.

Aggiornamento: il componente montato è il TBD62083APG, stessa piedinatura, per la caduta di tensione
(ADR-014). Lo schema tiene il simbolo dell'ULN2803A.

## ADR-003: HAT impilato con connettore 2×20

Motivo: tutti i pin usati stanno nelle prime 20 posizioni del connettore, quindi il 2×10 basta come
segnale ma si può inserire girato o spostato di una fila. Un 2×20 si infila in un modo solo e
risolve il problema dei jumper e dell'ordine dei fili.

Conseguenza: la scheda è nel formato HAT (65 × 56,5 mm), ha bisogno di quattro distanziali M2.5 sul
passo 58 × 49 per non scaricare la forza dei morsetti sul connettore, e non deve coprire nulla di
critico sul Pi 3 B+ (che non ha dissipatore attivo, quindi nessun foro).

## ADR-004: case stampato per Pi e scheda, scatola commerciale per il 230 V

Motivo: il case stampato risolve ingombri e passacavi in bassa tensione, dove non serve
autoestinguenza né tenuta. Il 230 V va in un contenitore commerciale da guida DIN, che ha già IP,
resistenza al calore e fissaggi.

Conseguenza: due contenitori e un cavo di comando fra i due.

## ADR-005: JLCPCB per la revisione 1

Motivo: cinque pezzi per pochi euro, profilo DRC noto, e le skill di analisi sanno già produrre BOM e
CPL nel formato che accetta. La prima scheda serve per sbagliare.

Conseguenza: dogana e attesa di un paio di settimane. Se in futuro serve fattura UE, PCB4EU o
PCB Cart sono le alternative da valutare, non un cambio da fare adesso.

## ADR-006: quattro relè sempre montati, la caldaia in due varianti

La misura sui fili del termostato ambiente (caldaia a condensazione Daikin D2CND028A1AB, morsetti
X2M 5-6) ha dato **260 V in continua** e 0 V in alternata. Il manuale Daikin lo conferma: X2M è la
morsettiera a 230 V e il termostato On-Off "must have volt-free dry contact (230 V AC)". La scheda
legge il contatto con la rete raddrizzata attraverso resistenze di alto valore: quei fili non sono
bassissima tensione e non vanno sulla scheda.

La stessa caldaia ha però un ingresso **OpenTherm a bassa tensione su X1M 3-4** (manuale d'uso
3P469438-5R: "Daikin Opentherm room thermostat", errore U4-65), e la specifica OpenTherm v2.2 §3.5
obbliga la caldaia ad accendersi quando quei due fili vengono chiusi fra loro.

Decisione: la scheda monta **sempre quattro relè** (K1-K4 e J5). Il quarto canale serve la caldaia
in una delle due varianti, scelte con una prova sul posto:

- **Variante A, OpenTherm (preferita).** I due fili che oggi arrivano a X2M 5-6 si spostano su X1M
  3-4. Sul cavo restano circa 18 V; i fili vanno direttamente su J5 e K4 li chiude come un
  termostato. Se in futuro si aggiunge un OpenTherm Gateway, si mette fra il cavo e J5 senza
  cambiare la scheda.
- **Variante B, relè nella scatola a muro.** Se la caldaia non accetta il contatto su X1M 3-4 (non
  parte o mostra U4-65), i fili restano su X2M 5-6 e finiscono su un relè d'interfaccia DIN con
  bobina a 5 V nella scatola a muro. K4 comanda quella bobina: un ponticello porta il `+5V` da J7.1 a
  J5.2 (COM), un secondo ponticello porta J5.1 (NO) a J7.5, che sul PCB non è collegato e fa solo da
  punto di serraggio, e da lì il quinto conduttore del cavo va al `+` della bobina; il `-` va al
  `GND` del cavo.

`Pins:Heating` (GPIO18) e il codice non cambiano in nessuna delle due.

Conseguenze:

- La scheda **non** è adatta alla rete su nessun canale: piste dei contatti da 0,25 mm a 0,3 mm dalle
  altre. Su J5 vanno solo i fili OpenTherm o i 5 V verso la scatola, mai i fili di X2M.
- Un quarto relè libero c'è solo in variante A, perché in variante B K4 comanda la bobina remota. Un
  relè davvero libero anche in variante B chiede una revisione B del PCB: i canali 7 e 8 del driver
  sono già nel componente ma non arrivano a nessun morsetto.
- In variante B K4 commuta 5 V e circa 40 mA, sotto il carico minimo dichiarato da Finder (10 V,
  5 mA): funziona, ma su anni il contatto può diventare meno affidabile (ADR-016).
- In variante B la caldaia dipende dalla scatola a muro e la scheda occupa il pin 12 del Pi che oggi
  comanda il modulo relè: la scatola, almeno con il relè della caldaia, si installa prima o insieme
  alla scheda. Il contatto del relè DIN apre una continua a 260 V: il potere di interruzione in
  continua va confrontato con la corrente del termostato, che misura l'elettricista.
- Il modulo relè di oggi porta 260 V in una scatola di derivazione accanto al Pi ed è fuori
  specifica: fino alla prova o alla sostituzione resta chiuso e non si tocca sotto tensione.

## ADR-007: sonda alimentata a 3,3 V

Motivo: il livello logico del DS18B20 è riferito alla sua alimentazione. A 5 V servirebbe un data
line a 3,5 V minimi, che un GPIO da 3,3 V non garantisce, e il pull-up andrebbe verso i 5 V mettendo
a rischio il pin. A 3,3 V è dentro specifica.

Conseguenza: il connettore della sonda cambia rispetto a oggi (3,3 V invece di 5 V). Con 60 cm di
cavo il margine di rumore è abbondante.

## ADR-008: pull-up 4,7 kΩ, 100 Ω in serie, diodo ESD

Motivo: il pull-up è quello che il kernel si aspetta, la resistenza in serie e il diodo costano
venti centesimi e proteggono il pin da quello che entra dal cavo.

Conseguenza: nessuna, se non due componenti in BOM.

## ADR-009: fusibile polimerico da 1,1 A sul 5 V

Motivo: il 5 V del connettore del Pi non è protetto lato scheda. Un corto sulla HAT tirerebbe giù il
Raspberry. Il polimerico da 1,1 A tiene i 420 mA di regime e interviene su un guasto.

Conseguenza: nessuna, se non la caduta di tensione del polimerico, trascurabile a queste correnti.

## ADR-010: solo contatti NO

Motivo: oggi i moduli usano `COM` e `NO`, e i cancelli e la caldaia si comandano chiudendo. Portare
anche `NC` significa due morsetti in più per canale e un modo in più di sbagliare il collegamento.

Conseguenza: se un domani serve un contatto normalmente chiuso, si cambia relè con uno a due scambi.

## ADR-011: la revisione A dello schema è generata, non disegnata a mano

`hardware/rev-a/kicad/generate.py` scrive `poderebot-io.kicad_sch` con una libreria Python: i componenti
sono in una tabella e la connettività è un dizionario piedino-net, quindi si verifica leggendo il
codice e l'ERC invece di guardare i fili.

Motivo: un PCB fatto a mano in un file di testo è una fonte di errori silenziosi, mentre il netlist
generato è verificabile riga per riga, e le etichette sui piedini rendono esplicito ogni net.

Conseguenza: lo schema ha l'aria di un netlist e non di un disegno da rivista. Va benissimo per
portare il progetto al layout; se un domani lo si ridisegna a mano in KiCad, lo script diventa
storia e resta come documentazione della revisione A. **Non rilanciare lo script su uno schema
modificato a mano**: lo sovrascrive.

## ADR-012: niente LED di stato sui quattro canali

La scheda HAT è 65 × 56 e ci stanno quattro relè, sette morsetti, il driver e i passivi. Nella
prima stesura c'erano cinque LED con le loro resistenze: non entravano senza comprimere tutto il
resto, e il packer ne lasciava fuori metà.

Motivo: lo stato dei canali si legge dal pannello e da Telegram, che è più comodo di guardare dentro
una scatola chiusa. Il LED che resta è quello di presenza alimentazione.

Conseguenza: se in revisione B servono, si recuperano con i relè più piccoli introdotti in ADR-013.

## ADR-013: relè Finder 32.21 al posto del Songle

Il relè della revisione A era il Songle SRD, 19,2 × 15,6 mm. Il Finder 32.21 SPST-NO, che KiCad ha
già come footprint (`Relay_SPST_Finder_32.21-x300`), misura 20,9 × 10,6: stessa larghezza, **5,4 mm
in meno di profondità**.

Motivo: è un componente europeo, si compra da TME o DigiKey con datasheet vero, ed è più piccolo,
quindi libera spazio. Con il Songle quattro resistenze finivano sul lato inferiore; con il Finder
stanno tutte sopra.

Conseguenza: i piedini cambiano nome (bobina `A1`/`A2`, contatti `11`/`14` invece di `1`/`2`/`3`/`5`)
e il codice d'ordine è `32.21.7.005.4300`: bobina sensibile 5 V, contatto NO in AgSnO2, l'unico
materiale del catalogo attuale.

## ADR-014: TBD62083APG al posto dell'ULN2803A

Il relè scatta da 3,9 V (datasheet Finder, bobina 5 V: 125 Ω, 40 mA). L'ULN2803A è un Darlington e
in saturazione cade 0,9 V tipici e 1,1 V massimi a 100 mA (datasheet ST); con il 5 V del Pi e il
polifusibile, alla bobina arrivano 3,9-4,1 V. Un relè caldo o un alimentatore che cala sotto i 5 V
lo lasciano aperto.

Il TBD62083APG di Toshiba è un DMOS nello stesso DIP-18 con la stessa piedinatura (ingressi 1-8,
GND 9, COMMON 10, uscite 18-11). Ha resistenza di uscita di 3,25 Ω massimi, cioè 0,13 V a 40 mA,
accende pienamente con 2,5 V in ingresso (il GPIO garantisce 3,0 V) e ha i diodi di ricircolo verso
COMMON come l'ULN.

Conti con il caso peggiore: 4,75 V dal Pi, 0,04 V sul polifusibile (0,18 Ω × 0,2 A), 0,13 V sul
driver: 4,58 V alla bobina, 0,68 V sopra l'aggancio.

Conseguenza: nessuna modifica al PCB. Lo schema tiene il simbolo `ULN2803A` con valore
`TBD62083APG`, e la BOM avverte di non montare l'ULN.

## ADR-015: scheda e coperchio serrati dai distanziali

Il Pi e la scheda non poggiano sul case: quattro viti M2,5 entrano dal fondo, attraversano il Pi e si
avvitano in distanziali femmina-femmina da 11 mm; la scheda si appoggia sopra e la chiudono quattro
distanziali maschio-femmina da 15 mm, su cui si avvita il coperchio.

Motivo: la prima versione del case aveva i fori del coperchio senza niente in cui avvitarsi, le
aperture delle porte del Pi sui lati sbagliati e l'altezza della scheda calcolata senza gli appoggi.
Con i distanziali la geometria del case si riduce a pareti e aperture, e la forza sui morsetti finisce
sulle colonne invece che sul connettore.

Conseguenza: 11 mm fra Pi e scheda impongono un connettore femmina standard da 8,5 mm (8,5 + 2,5 di
base dei pin del Pi). I 15 mm sopra la scheda coprono il componente più alto (elettrolitico, 11-12
mm) con margine.

## ADR-016: contatti dei relè e carico minimo

Il Finder 32.21 attuale ha solo contatti AgSnO2, con carico minimo di 500 mW (10 V, 5 mA). Gli
ingressi delle centrali dei cancelli e del termostato sono segnali, spesso sotto questa soglia: il
relè chiude lo stesso, ma su anni un contatto in argento che porta pochi milliampere può ossidarsi e
diventare intermittente.

Motivo per tenerlo: i moduli relè usati finora hanno lo stesso tipo di contatto e funzionano; non
esiste una variante dorata nello stesso footprint.

Conseguenza: prima del montaggio si misura la corrente di ogni contatto. Se resta sotto i 5 mA e un
canale diventa intermittente, la revisione B passa a un relè con contatti dorati sui canali di
segnale.

Misure: gli ingressi dei cancelli sono a 14 V in alternata, sopra i 10 V minimi; la corrente è ancora
da misurare. La caldaia non riguarda più questi relè (ADR-006).

