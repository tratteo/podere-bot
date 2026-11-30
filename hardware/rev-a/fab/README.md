# Fabbricazione e BOM

- `bom.csv` esportato dallo schema, con MPN e codice LCSC per riga.
- `gerber/` con i file di rame, serigrafia, maschera, contorno e fori.
- `cpl.csv` con le posizioni, serve solo se un giorno si fa assemblare la scheda.

Si rigenerano con `pwsh hardware/rev-a/scripts/build.ps1 -Gerbers -Bom`.

## Ordine su JLCPCB, revisione 1

1. Zippare il contenuto di `gerber/`, non la cartella.
2. JLCPCB, `Add gerber file`, caricare lo zip.
3. Controllare l'anteprima: contorno chiuso, fori al posto giusto, serigrafia leggibile.
4. Parametri: 2 strati, 1,6 mm, 1 oz, HASL con piombo, colore verde, 5 pezzi, senza assemblaggio.
5. Marcatura dei pezzi non necessaria, la serigrafia ha già revisione e data.
6. Spedizione: scegliere l'opzione che include dogana e IVA, altrimenti il corriere chiede il
   pagamento alla consegna.
7. Salvare lo zip ordinato in questa cartella con la data, così una revisione si può riordinare
   identica anche a distanza di mesi.

Tempi attesi: 3-5 giorni di produzione più spedizione, in totale un paio di settimane.

## Componenti

Si comprano a parte, da LCSC se si vuole un ordine solo con la scheda, da TME se si vuole roba in
Europa senza dogana e con componenti di marca garantita. La lista con i codici è in `bom.csv`; le
quantità tengono conto di qualche pezzo di scorta per i componenti da due centesimi.

## Cosa verificare prima di pagare

- Nessun errore nel DRC (`hardware/rev-a/build/drc.rpt`).
- Ogni riga della BOM ha un MPN, nessuna riga con `MPN` vuoto.
- Il connettore 2×20 ha il foro di riferimento al pin 1 in serigrafia.
- I morsetti sono nella posizione che il case si aspetta.
