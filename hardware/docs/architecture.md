# Architettura di destinazione

```mermaid
flowchart LR
  subgraph SELV["Dominio SELV, dentro il case stampato"]
    PSU["Alimentatore 5 V / 2,5 A"] --> PI["Raspberry Pi 3 B+"]
    PI -->|"connettore 2x20"| HAT["Scheda HAT"]
    HAT --- ULN["Driver U1 TBD62083APG"]
    ULN --- RL["4 rele 5 V"]
    HAT --- OW["1-Wire, pull-up 3,3 V"]
    OW --- S["DS18B20, 60 cm"]
    RL --- M["Morsetti cancelli e caldaia"]
    ULN --- CTL["Connettore comando 6 vie"]
  end
  M --> GC["Centrali dei cancelli, 14 V AC"]
  M -->|"variante A, doppino 30 m"| OT["Caldaia, OpenTherm X1M 3-4"]
  CTL -->|"cavo 5 V"| BOX
  subgraph BOX["Scatola a muro, dominio rete"]
    SSR["2 SSR 15 A zero-cross"] --> F["2 fusibili 6,3 A"]
    F --> OUT["Luci giardino, 1 kW max"]
    MOV["MOV 275 V"] --- SSR
    RC["Variante B: relè DIN caldaia, bobina 5 V"] --> CL["Termostato caldaia X2M 5-6, 260 V DC"]
  end
  NET["Rete 230 V protetta"] --> SSR
```

Il sorgente è `docs/diagrams/system.dot`, l'SVG si rigenera con `scripts/diagrams.ps1`.

## Due domini, un confine

**SELV, dentro il case.** 5 V, 3,3 V e i contatti verso i cancelli (14 V in alternata). Niente rete,
quindi nessun vincolo di distanze di sicurezza sul PCB e nessun obbligo di materiale autoestinguente
per il case.

**Rete, nella scatola a muro.** I due circuiti delle luci del giardino e, solo in variante B, il relè
della caldaia, il cui ingresso termostato X2M 5-6 è a 260 V in continua (ADR-006). Tutto quello che sta
qui è roba commerciale da guida DIN più un cavo di comando a bassa tensione che entra da un
passacavo. La separazione non è una scelta estetica: è quello che tiene l'impianto fuori dal DM 37/08
per la parte che costruiamo noi.

**Il confine è il connettore a 6 vie.** Porta 5 V, GND, le due linee delle luci che il driver U1 chiude a
massa e, in variante B, i 5 V commutati da K4 verso il relè della caldaia. Nel senso opposto non passa nulla, quindi un guasto nella scatola a muro non può portare rete
sulla scheda.

## Percorso di un comando

Cancello automatico: `GPIO22` alto, 600 ms, il driver U1 porta a massa il capo della bobina di K2, il
contatto `COM`-`NO` si chiude verso il morsetto J3, la centrale del cancello riceve l'impulso e parte.
Dopo 600 ms il pin torna basso, la bobina si scarica sul diodo interno del driver, il contatto si
riapre.

Caldaia: `GPIO18` (`Pins:Heating`) resta alto finché la caldaia deve andare e K4 resta chiuso. In
variante A il contatto di K4 chiude i due fili OpenTherm di X1M 3-4, a circa 18 V, e la caldaia lo
legge come richiesta di calore. In variante B K4 manda i 5 V del cavo alla bobina del relè DIN nella
scatola a muro, il cui contatto chiude l'ingresso X2M 5-6 a 260 V in continua, che non tocca mai la
scheda (ADR-006).

Luce del giardino: `GPIO23` alto, il driver porta a massa `CTL1`, l'SSR nella scatola a muro vede i 5 V
del cavo sul suo ingresso e accende la linea. Con `GPIO23` basso l'SSR si spegne all'attraversamento
dello zero, quindi il carico non fa più di un semiciclo.

## Stato sicuro

Il codice all'avvio apre tutti i pin disponibili come uscite e li mette bassi, quindi a bot avviato i
relè sono a riposo. Il buco è la finestra fra l'accensione e l'avvio del bot: lì i pin sono ingressi
flottanti e il driver potrebbe eccitarsi con il rumore. Per questo ogni ingresso del driver ha un
pull-down da 10 kΩ: a Pi spento o in boot i relè restano aperti per costruzione, non per fortuna.

## Guasti e cosa succede

| Guasto | Effetto | Mitigazione |
|--------|---------|-------------|
| Si stacca il connettore 2×20 | tutto spento | è l'unico connettore, non c'è ordine da sbagliare |
| Si interrompe il cavo di comando | luci spente | l'SSR si spegne senza segnale |
| Bobina in corto | canale sempre acceso | relè a contatto pulito, il carico non è alimentato dalla scheda |
| Driver in corto su un canale | relè permanentemente eccitato | l'impulso è momentaneo, il rischio vero è la caldaia, che `HeatingMonitorDaemon` segnala dopo 4 ore |
| Si interrompe il doppino o, in variante B, il quinto conduttore | caldaia spenta | `HeatingMonitorDaemon` vede la temperatura scendere |
| Doppino in corto, o in variante B quinto conduttore in corto verso `+5V` | caldaia sempre accesa | `HeatingMonitorDaemon` segnala la caldaia accesa troppo a lungo |
| Perdita di rete | luci spente, cancelli continuano a funzionare | il 230 V è confinato |
| Sonda scollegata | nessuna temperatura locale | il bot la segnala già in `Sistema › Sensori` |

## Perché non una scheda unica con il 230 V

Sarebbe più compatta, ma porterebbe la rete dentro il case stampato, imporrebbe distanze e slot di
isolamento su un PCB da 65 mm, renderebbe il case un problema di sicurezza e sposterebbe la
responsabilità dell'impianto su una scheda fatta in casa. Il cavo di comando costa quattro fili e
tiene tutto separato.
