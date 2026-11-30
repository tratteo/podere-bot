# Montaggio su JLCPCB

Quattro file per la scheda revisione D, generati da `fab/jlcpcb.py` leggendo il PCB:

| File | Contenuto |
|---|---|
| `bom-full.csv` + `cpl-full.csv` | 26 pezzi: 16 SMD e 10 a foro passante, coordinate dall'angolo della scheda |
| `bom-smd.csv` + `cpl-smd.csv` | solo i 16 SMD, quelli che JLCPCB monta sempre |
| `cpl-*-absolute.csv` | le stesse posizioni nelle coordinate dei Gerber (x 100..180, y -104..-44): con queste non serve nessun allineamento |

JLCPCB chiede "i componenti sembrano spostati rispetto alla scheda, vuoi allineare?": succede perché i
Gerber hanno l'origine in coordinate assolute mentre `cpl-full.csv` parte dall'angolo della scheda.
Si risponde **sì** e si controlla l'anteprima, oppure si carica direttamente `cpl-full-absolute.csv`.

Si caricano su JLCPCB dopo aver scelto "PCB Assembly": la distinta nella sezione BOM, le posizioni
nella sezione CPL. I codici LCSC sono già scritti nel campo `LCSC Part #`, quindi non serve
compilare a mano la colonna dei codici.

## Come si ordina, passo per passo

1. `https://cart.jlcpcb.com/quote`, pulsante **Add gerber file**: si carica
   `hardware/rev-d/fab/poderebot-io-revD.zip`.
2. Nelle opzioni: 2 strati, 1,6 mm, HASL, 5 pezzi, colore a piacere.
3. Attivare **PCB Assembly** ("Assemble your PCB boards") e scegliere **Both sides**: R1-R8 stanno
   sotto, con "Top only" resterebbero fuori.
4. Continuare: si apre la pagina di montaggio, con le sezioni **BOM** e **CPL**. Caricare lì
   `bom-full.csv` e `cpl-full.csv` (oppure la coppia `-smd`).
5. JLCPCB associa da solo i codici LCSC. Controllare che non ci siano parti "unmatched", guardare
   l'anteprima 3D e poi pagare.

## Cosa è dentro

- **SMD (16):** R1-R8 sul lato inferiore, R11, R12, R13, C2, C3, C4, D5 e D6 sul superiore.
- **Foro passante (10):** U1 (DIP-18), F1, C1 e i morsetti J2, J3, J4, J5, J6, J8, J9.

## Cosa è fuori, e perché

| Pezzo | Motivo |
|---|---|
| K1-K6 (6 relè Finder) | non è nel catalogo LCSC: si compra da Cariati e si salda a mano |
| J1 (2x20 femmina) | su LCSC ci sono solo pin header maschi: si compra su Amazon (5 pezzi, 14,99 €) |
| J7 (6 vie) | il footprint ha sei piazzole ma lo ordiniamo come due blocchi da 3 vie, che un pick-and-place non può montare |
| J10 (1x3) | opzionale, serve solo se si comanda la caldaia con un modulo esterno |
| R9 | DNP: si salda solo con J10 |

## Cose da guardare prima di pagare

- **Foro passante: meglio evitarlo.** Provato il 12 dicembre: JLCPCB posiziona i morsetti e il DIP-18
  spostati di 2-3 mm rispetto ai pad, e i pezzi girati risultano spostati quando li si ruota
  nell'anteprima. Il punto di riferimento delle loro librerie per queste famiglie non coincide con il
  centro dei pad del nostro footprint, e gli scostamenti cambiano da famiglia a famiglia. Gli SMD
  invece cadono esatti. Per questo conviene ordinare con `bom-smd.csv` e `cpl-smd.csv` e saldare a
  mano gli undici pezzi a foro passante: sono grandi, hanno piazzole larghe e entrano in un verso solo.
- **Doppia faccia.** R1-R8 stanno sotto la scheda: JLCPCB fa una seconda passata e la addebita
  (indicativamente 1,5-3 USD in più, più la dima).
- **Foro passante.** I dieci pezzi THT dipendono da quello che JLCPCB accetta di saldare in quel
  momento: se il preventivatore ne rifiuta qualcuno, si passa al file `smd` e si saldano a mano.
- **Impronta dei morsetti.** Nel file compare l'impronta KiCad `MaiXu MX126 5.0`, ma il pezzo
  ordinato è il KF301 5.0: stesso passo e stessi fori, marca diversa. JLCPCB può segnalarlo come
  avviso.
- **Rotazione.** Guardare l'anteprima 3D di JLCPCB: alcuni footprint richiedono uno scostamento di
  90 o 180 gradi rispetto a quello che scrive KiCad. I pezzi simmetrici (resistenze, condensatori)
  non hanno problema; per U1 e i morsetti conviene controllare il piedino 1.
- **Lato inferiore.** Se si vuole evitare la seconda passata, R1-R8 si possono saldare a mano: sono
  otto 0805.

## Come si rigenera

```powershell
& "C:\Users\matteo\AppData\Local\Programs\KiCad\10.0\bin\python.exe" hardware/rev-d/fab/jlcpcb.py
```

Legge `kicad/poderebot-io.kicad_pcb`, quindi se si sposta un componente si rilancia prima
`layout.py` e `route.py`, poi questo.
