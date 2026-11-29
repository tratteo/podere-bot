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

## ADR-006: il relè della caldaia resta sulla scheda

Motivo: il contatto della caldaia arrivava da un termostato analogico a muro, quindi è un contatto
pulito a bassa tensione (verificare col multimetro, atteso 0-24 V). Non c'è rete, quindi non c'è
motivo di portarlo altrove.

Conseguenza: il morsetto caldaia è comunque da 300 V con 3 mm di distanza, così un domani che quel
circuito si scoprisse a 230 V non serve rifare la scheda. Se la misura desse 230 V, la decisione
cambia: relè Finder 40.31.7.005 nel locale caldaia e cavo esistente riusato come comando a 5 V.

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

`hardware/kicad/generate.py` scrive `poderebot-io.kicad_sch` con una libreria Python: i componenti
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
e il codice d'ordine va scelto con bobina 5 V.

