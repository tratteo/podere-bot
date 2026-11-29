# Progetto KiCad

Qui vive `poderebot-io.kicad_pro` con schema, layout, librerie e datasheet. Il progetto si crea in F2
e da quel momento è la fonte di verità elettrica: quello che non è nello schema non esiste.

## Convenzioni

- Nome base `poderebot-io`, revisione nella serigrafia (`rev A`, `rev B`).
- Due strati, 1,6 mm, 1 oz di rame, HASL. Nessun motivo per salire di strato su una scheda così.
- Piano di massa intero sul lato B, segnato con una zona e non con piste simulate.
- Sigle: `R`, `C`, `D`, `LED`, `U`, `K` per i relè, `J` per i connettori, `F` per il fusibile.
- Ogni componente ha `MPN` e `LCSC` come proprietà del simbolo: è da lì che esce la BOM.

## Regole di disegno per JLCPCB

Da impostare in `File > Board Setup > Design Rules` prima di tracciare, così il DRC dice la verità:

| Regola | Valore |
|--------|--------|
| Pista minima | 0,15 mm |
| Spaziatura minima | 0,15 mm |
| Foro minimo | 0,30 mm |
| Anello di rame minimo | 0,13 mm |
| Diametro via minimo | 0,60 mm con foro 0,30 mm |
| Serigrafia minima | 0,15 mm di tratto |

Il profilo completo lo conosce la skill `jlcpcb`, che va consultata quando si prepara l'ordine.

## Librerie

- Simboli e footprint standard KiCad quando esistono.
- Footprint custom solo quando serve davvero, salvati in `libs/` e versionati con il progetto.
- I modelli 3D dei relè e dei morsetti servono per il render e per il case: meglio averli subito.

## Export

Non si esporta a mano: `pwsh hardware/scripts/build.ps1 -All` fa ERC, DRC, SVG, Gerber, drill, CPL,
STEP e BOM. I report finiscono in `hardware/build/`, che è ignorato da git.
