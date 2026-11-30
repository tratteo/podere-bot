# Sicurezza elettrica

Documento breve ma non negoziabile. Riguarda due mondi separati, e la separazione è il progetto.

## Cosa costruiamo noi (SELV)

La scheda HAT e il case del Raspberry stanno interamente in bassissima tensione: 5 V, 3,3 V, e
contatti asciutti verso le centrali dei cancelli (14 V in alternata, misurati). La caldaia ci sta
solo sul suo ingresso OpenTherm a bassa tensione (X1M 3-4, variante A): l'ingresso termostato X2M 5-6
è a 260 V in continua (misurati) e in quel caso il relè va nella scatola a muro (variante B, ADR-006).

Regole che la scheda deve rispettare:

- Nessun conduttore a 230 V sul PCB, in nessuna revisione.
- Nessun canale regge la rete: piste da 0,25 mm a 0,3 mm dalle altre. Su J5 vanno solo i fili
  OpenTherm o i 5 V verso la scatola a muro, mai i fili di X2M 5-6.
- Oggi i 260 V della caldaia passano su un modulo relè hobby nella scatola di derivazione accanto al
  Pi, fuori specifica. Fino alla sostituzione la scatola resta chiusa e non si mettono le mani dentro
  con la caldaia alimentata.
- Il cavo di comando verso la scatola a muro porta solo 5 V.

## Cosa non costruiamo noi (230 V)

I due circuiti delle luci del giardino, e in variante B il relè della caldaia, stanno in una scatola a muro con
componenti commerciali da guida DIN, alimentata da un circuito già protetto. Il collegamento alla rete e la dichiarazione di
conformità dell'impianto sono di un elettricista abilitato: in Italia il DM 37/08 le lega
all'impianto, non all'apparecchio. Noi prepariamo una scatola cablata e certificata nei componenti,
lui la alimenta e firma.

Requisiti della scatola:

- Contenitore da guida DIN, IP55, con piastra metallica o membrana di ventilazione (13 W da smaltire).
- Alimentazione presa da un circuito con interruttore differenziale a monte.
- Interruttore automatico dedicato 10 A curva C.
- Fusibile ritardato da 6,3 A per ogni uscita, dentro la scatola.
- MOV da 275 V fra fase e neutro.
- Morsetti da 2,5 mm² e passacavi per alimentazione, uscite e cavo di comando.
- Solo in variante B: relè d'interfaccia DIN per la caldaia, bobina 5 V DC, isolamento rinforzato fra bobina e contatto.
  Il contatto apre una continua a 260 V: l'elettricista misura la corrente del termostato e verifica
  che stia dentro il potere di interruzione in continua del relè. I fili della caldaia entrano da un
  passacavo loro.
- Il cavo di comando a 5 V entra da un passacavo suo, separato dai cavi di rete. Se deve correre
  nello stesso tubo, il cavo va scelto per la tensione più alta.
- Etichetta `230 V` sull'esterno e schema elettrico incollato dentro lo sportello.

## Cose che si sbagliano facilmente

- Lavorare sotto tensione per "fare prima". Si stacca il generale, si verifica con il tester, poi si
  tocca.
- Mettere il cavo di comando nello stesso tubo dei cavi di rete senza che sia idoneo.
- Dimenticare il fusibile per uscita perché "tanto c'è il magnetotermico": quello protegge il cavo,
  non il SSR.
- Chiudere la scatola senza etichetta, e fra due anni nessuno sa più cosa comanda cosa.
- Montare l'SSR senza dissipatore perché "sono solo 4 ampere".

## Verifiche prima di dare tensione

1. Continuità e corti sul cablaggio a 230 V, con la scatola scollegata dalla rete.
2. Che il cavo di comando non abbia continuità verso fase o neutro.
3. Che gli ingressi SSR siano alimentati a 5 V e non a rete.
4. Con il generale staccato, misurare l'assenza di tensione sui morsetti di uscita.
5. Prima accensione con le luci scollegate, verificando solo la presenza di 230 V in uscita con il
   comando dato dal bot.
