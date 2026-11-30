# Hardware PodereBot

L'elettronica del bot: una scheda HAT per il Raspberry Pi 3 B+ con sei relè, bus 1-Wire e uscite
verso la scatola a muro, il suo case stampato, e il nodo sonda ESP32 che manda una temperatura via
Wi-Fi. Tutto quello che serve per ordinare, montare e modificare l'hardware sta qui.

## Da dove partire

**La revisione attuale è la D: `rev-d/`.** È quella da ordinare: il file per JLCPCB è
`rev-d/fab/poderebot-io-revD.zip`, la lista dei pezzi `rev-d/fab/ordine-tme.csv` (o
`ordine-digikey.csv`), il case `rev-d/case/tray.stl` e `lid.stl`. Si legge per primo
`rev-d/README.md`, poi `rev-d/pinout.md` per i collegamenti.

## Revisioni della scheda

Ogni revisione sta in una cartella sua, autonoma: progetto KiCad, script, file di fabbricazione,
case e documenti. Una revisione superata non si modifica più: le correzioni vanno in una revisione
nuova.

| Cartella | Stato | Cosa la distingue |
|---|---|---|
| `rev-a/` | superata | 4 relè Finder 32.21, 65 × 56 mm, 2 strati |
| `rev-b/` | superata | 6 relè Finder 34.51 (8,7 € l'uno), 65 × 56 mm, 4 strati |
| `rev-c/` | superata | 6 relè Finder 32.21, 80 × 60 mm, 2 strati; la revisione indipendente ha trovato morsetti di destra girati verso i relè, un piedino sopra l'header PoE del Pi e R13 saltata nella BOM |
| `rev-d/` | **attuale, da ordinare** | la rev C corretta, serigrafia generica, case più largo e più alto |

I README delle revisioni B e C citano la rev A con i vecchi percorsi (`hardware/kicad`,
`hardware/fab`, `hardware/case`): oggi sono `rev-a/kicad`, `rev-a/fab`, `rev-a/case`.

## Cartelle

```
hardware/
  README.md        questo indice
  docs/            documenti comuni a tutte le revisioni
  scripts/         strumenti comuni: diagramma a blocchi, controllo degli STL
  rev-a/ … rev-d/  una cartella per revisione della scheda
  sensore-esp32/   case del nodo sonda ESP32 (in lavorazione)
  datasheets/      datasheet e manuali (non in git)
```

## Documenti comuni

| File | Contenuto |
|------|-----------|
| `docs/as-built.md` | com'è l'impianto oggi, misure e punti dolenti |
| `docs/architecture.md` | architettura di destinazione, domini di tensione, flusso dei segnali |
| `docs/safety.md` | 230 V, separazione, norme, cosa fa chi |
| `docs/decisions.md` | decisioni di progetto con motivazione (ADR) |
| `docs/enclosure.md` | contenitori: case del Pi, nodo sonda, scatola a muro |
| `docs/diagrams/system.svg` | diagramma a blocchi del sistema |

Mappa dei pin, netlist, bilancio di potenza e collaudo dipendono dalla revisione e stanno nella sua
cartella.

## Decisioni ferme

1. Il 230 V non entra nel case del Pi: i circuiti del giardino stanno in una scatola a muro
   separata, comandata da un cavo a bassa tensione. La scheda è solo SELV.
2. Relè elettromeccanici saldati sulla scheda, pilotati da un TBD62083APG (pin-compatibile ULN2803A).
3. Scheda in formato HAT impilata sul Pi con un connettore 2×20 femmina, nessun jumper.
4. Case stampato per Pi e scheda; scatola commerciale da guida DIN per il 230 V.
5. JLCPCB per il PCB, JLC3DP per i case.
6. La caldaia usa K4 sul suo ingresso OpenTherm a bassa tensione (X1M 3-4, modalità A), oppure un relè
   nella scatola a muro comandato da K4 (modalità B), oppure un modulo esterno su J10 (modalità C):
   l'ingresso termostato X2M 5-6 è a 260 V in continua e non arriva mai alla scheda (ADR-006).
7. Sonda DS18B20 alimentata a 3,3 V con pull-up a 3,3 V.

Il dettaglio e il perché di ognuna stanno in `docs/decisions.md`.

## Come si lavora su una revisione

Schema e PCB si generano con script deterministici, con la Python che KiCad porta con sé: il PCB è il
risultato, non la fonte. Se serve spostare qualcosa si cambia `layout.py` e si rilancia la catena,
non si edita il PCB a mano. I comandi esatti sono nel README di ogni revisione; per la D:

```powershell
$py = 'C:\Users\matteo\AppData\Local\Programs\KiCad\10.0\bin\python.exe'
pwsh hardware/rev-d/scripts/build.ps1 -Erc -Netlist
& $py hardware/rev-d/kicad/layout.py
& $py hardware/rev-d/kicad/route.py
pwsh hardware/rev-d/scripts/build.ps1 -Drc -Gerbers -Svg -Step -Bom
```

Il diagramma a blocchi si rigenera dal sorgente Graphviz con `pwsh hardware/scripts/diagrams.ps1`.
