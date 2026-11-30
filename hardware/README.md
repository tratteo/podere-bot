# Hardware PodereBot

Scheda di interfaccia per il Raspberry Pi 3 B+ che sostituisce i quattro moduli relè da banco e i
jumper volanti, più la scatola a muro per le luci del giardino.

Questa cartella è la fonte di verità dell'hardware: schema, layout, BOM, Gerber e case stanno qui, e
la mappa dei pin è allineata a `appsettings.json` del bot.

## Stato

| Fase | Cosa | Stato |
|------|------|-------|
| F0 | Tool e struttura | fatto |
| F1 | Formalizzazione (documenti) | fatto, da rivedere |
| F2 | Schema elettrico KiCad | fatto, ERC pulito |
| F3 | BOM e acquisti | da fare |
| F4 | Layout, DRC, Gerber | fatto: piste tracciate, DRC pulito, Gerber in `fab/gerber/` |
| F5 | Case parametrico | da fare |
| F6 | Montaggio e collaudo | da fare |

## Decisioni bloccate

1. Il 230 V non entra nel case del Pi: i due circuiti del giardino stanno in una scatola a muro
   separata, comandata da un cavo di segnale a bassa tensione.
2. Relè elettromeccanici saldati sulla scheda, pilotati da un TBD62083APG (pin-compatibile ULN2803A).
3. Scheda in formato HAT impilata sul Pi con un connettore 2×20 femmina, nessun jumper.
4. Case stampato in PETG per Pi e scheda, scatola commerciale da guida DIN per il 230 V.
5. JLCPCB per la revisione 1.
6. Quattro relè sempre montati. La caldaia usa K4 sul suo ingresso OpenTherm a bassa tensione
   (X1M 3-4, variante A) oppure, se non lo accetta, un relè nella scatola a muro comandato da K4,
   perché l'ingresso termostato X2M 5-6 è a 260 V in continua (variante B, ADR-006).
7. Sonda DS18B20 alimentata a 3,3 V con pull-up a 3,3 V, cavo 60 cm.

Il dettaglio e il perché di ognuna stanno in `docs/decisions.md`.

## Struttura

```
hardware/
  docs/                 documentazione di progetto
  docs/diagrams/        diagrammi a blocchi (sorgente .dot e .svg generato)
  kicad/                progetto KiCad 10 (schema, layout, librerie, datasheet)
  fab/                  BOM, Gerber, drill, CPL, note di fabbricazione
  case/                 case.scad e i suoi export
  scripts/              generazione diagrammi e export KiCad
```

## Documenti

| File | Contenuto |
|------|-----------|
| `docs/as-built.md` | com'è adesso l'impianto, misure e punti dolenti |
| `docs/architecture.md` | architettura di destinazione, domini di tensione, flusso dei segnali |
| `docs/pinout.md` | Raspberry, scheda, morsetti, colori dei fili |
| `docs/netlist.md` | net per net, i piedini collegati: verifica del progetto senza leggere lo schema |
| `docs/power-budget.md` | correnti, dissipazioni, sezioni delle piste |
| `docs/safety.md` | 230 V, separazione, norme, cosa fa chi |
| `docs/decisions.md` | decisioni di progetto con motivazione |
| `docs/assembly-and-test.md` | ordine di saldatura e collaudo canale per canale |
| `docs/enclosure.md` | vincoli e misure per il case |

## Come si usa

Aprire il progetto con KiCad 10 (`hardware/kicad/`), che è l'unico modo per modificare schema e
layout. Layout e piste però sono generati da due script deterministici, con la Python che KiCad
porta con sé: `kicad/layout.py` posiziona i componenti e stende il piano di massa, `kicad/route.py`
cancella le piste esistenti e le ritraccia tutte. Se serve spostare qualcosa, si cambia `layout.py`
e si rilancia la catena, non si edita il PCB a mano.

```powershell
$py = 'C:\Users\matteo\AppData\Local\Programs\KiCad\10.0\bin\python.exe'
& $py hardware\kicad\layout.py
& $py hardware\kicad\route.py
```

Gli export si rigenerano da riga di comando:

```powershell
pwsh hardware/scripts/build.ps1 -All
```

Il diagramma a blocchi si rigenera dal sorgente Graphviz:

```powershell
pwsh hardware/scripts/diagrams.ps1
```

Gli artefatti generati (SVG dello schema, Gerber, render) sono in `docs/diagrams/` e `fab/` e si
possono committare: sono piccoli e servono a chi non ha KiCad installato.
