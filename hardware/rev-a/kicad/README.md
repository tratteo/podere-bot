# Progetto KiCad

Qui vive `poderebot-io.kicad_pro` con schema, layout, librerie e datasheet. Il progetto si crea in F2
e da quel momento è la fonte di verità elettrica: quello che non è nello schema non esiste.

## Come è nato lo schema

`generate.py` scrive `poderebot-io.kicad_sch` usando `kicad-sch-api`: i componenti stanno in una
tabella (`PLACEMENT`), la connettività è un dizionario piedino-net (`NETS`), e ogni piedino porta
un'etichetta locale col nome del net invece di un filo. Così il netlist si legge dal codice e si
verifica con l'ERC, senza dipendere dal tracciamento dei fili.

```powershell
cd hardware/rev-a/kicad
python -m venv .venv
.venv/Scripts/python.exe -m pip install -r requirements.txt
.venv/Scripts/python.exe generate.py
kicad-cli sch upgrade poderebot-io.kicad_sch
kicad-cli sch erc --severity-all --output ../build/erc.rpt poderebot-io.kicad_sch
```

Serve `KICAD_SYMBOL_DIR` puntato a `...\KiCad\10.0\share\kicad\symbols`; lo script se lo imposta da
solo se la cartella esiste al percorso standard.

**Attenzione:** lo script sovrascrive lo schema. Se lo modifichi a mano in KiCad, non rilanciarlo.

Lo stato attuale è ERC senza violazioni: zero errori e zero warning, con le librerie risolte grazie a
`sym-lib-table`, `fp-lib-table` e al file di progetto.

## Convenzioni


- Nome base `poderebot-io`, revisione nella serigrafia (`rev A`, `rev B`).
- Due strati, 1,6 mm, 1 oz di rame, HASL. Nessun motivo per salire di strato su una scheda così.
- Piano di massa intero sul lato B, segnato con una zona e non con piste simulate.
- Sigle: `R`, `C`, `D`, `LED`, `U`, `K` per i relè, `J` per i connettori, `F` per il fusibile.
- Ogni componente acquistabile ha `MPN`, `Manufacturer` e, dove serve, `BOM Comments` come proprietà
  del simbolo: è da lì che esce `fab/bom.csv`.

## Campi d'acquisto

I campi stanno in `mpn.json` e si scrivono nello schema con gli script della skill `bom`, perché
`generate.py` non li conosce. Dopo ogni rilancio di `generate.py`:

```powershell
$bom = "$env:USERPROFILE\.config\opencode\skills\bom\scripts"
python "$bom\edit_properties.py" hardware\kicad\poderebot-io.kicad_sch --updates hardware\kicad\mpn.json
python "$bom\bom_manager.py" export hardware\kicad\poderebot-io.kicad_sch -o hardware\fab\bom.csv
```

U1 usa il simbolo `ULN2803A` ma il valore e il componente montato sono `TBD62083APG`, con la stessa
piedinatura (ADR-014).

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

Non si esporta a mano: `pwsh hardware/rev-a/scripts/build.ps1 -All` fa ERC, DRC, SVG, Gerber, drill, CPL,
STEP e BOM. I report finiscono in `hardware/rev-a/build/`, che è ignorato da git.
