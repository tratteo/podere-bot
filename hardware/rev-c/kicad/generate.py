"""Genera lo schema KiCad della scheda PodereBot IO, revisione C.

Lo schema e' una rete di etichette: ogni piedino dei componenti porta una linea corta e
un'etichetta globale col nome del net, cosi' la connettivita' e' esplicita e verificabile
senza dipendere dal tracciamento dei fili. Le poche connessioni locali (resistenza + LED)
sono fili veri.

Uso:
    .venv/Scripts/python.exe generate.py

Lo script sovrascrive poderebot-io.kicad_sch: se lo schema e' stato modificato a mano in
KiCad, non rilanciarlo. Vale come generatore della revisione C, non come sincronizzatore.

Rispetto alla revisione B cambiano solo i rele': sei Finder 32.21.7.005.4300 (SPST-NO, 20,9 x
10,6 mm, contatti 11 e 14) al posto dei 34.51. Il resto e' identico: canali 7 e 8 del driver su
GPIO25 e GPIO12 con i loro pull-down (R7, R8), morsetti J8 e J9 per i loro contatti, polifusibile
con footprint proprio, connettore J10 a tre piedini per il modulo rele' esterno della caldaia
(modalita' C) con la resistenza in serie R9 da 100 ohm sul segnale GPIO18.

I campi d'acquisto (MPN, Manufacturer, Datasheet, BOM Comments) non stanno qui ma in mpn.json:
dopo un rilancio si riapplicano con edit_properties.py della skill bom (vedi rev-c/README.md).
"""

from __future__ import annotations

import os
import re
from pathlib import Path

KICAD_SYMBOLS = Path(r"C:\Users\matteo\AppData\Local\Programs\KiCad\10.0\share\kicad\symbols")
os.environ.setdefault("KICAD_SYMBOL_DIR", str(KICAD_SYMBOLS))

import kicad_sch_api as ksa
from kicad_sch_api.core.types import Point

OUT = Path(__file__).with_name("poderebot-io.kicad_sch")

# ---------------------------------------------------------------- componenti

R_0805 = "Resistor_SMD:R_0805_2012Metric"
C_0805 = "Capacitor_SMD:C_0805_2012Metric"
CP_RADIAL = "Capacitor_THT:CP_Radial_D6.3mm_P2.50mm"
LED_0805 = "LED_SMD:LED_0805_2012Metric"
DIP18 = "Package_DIP:DIP-18_W7.62mm"
TB2 = "TerminalBlock:TerminalBlock_MaiXu_MX126-5.0-02P_1x02_P5.00mm"
TB3 = "TerminalBlock:TerminalBlock_MaiXu_MX126-5.0-03P_1x03_P5.00mm"
TB6 = "TerminalBlock:TerminalBlock_MaiXu_MX126-5.0-06P_1x06_P5.00mm"
PI_HEADER = "Connector_PinSocket_2.54mm:PinSocket_2x20_P2.54mm_Vertical"
PIN_HEADER_3 = "Connector_PinHeader_2.54mm:PinHeader_1x03_P2.54mm_Vertical"
RELAY = "Relay_THT:Relay_SPST_Finder_32.21-x300"
RELAY_SYMBOL = "Relay:FINDER-32.21-x300"
RELAY_MPN = "32.21.7.005.4300"
FUSE = "PodereBot:Fuse_Bourns_MF-R110"
SOD323 = "Diode_SMD:D_SOD-323"

PLACEMENT = {
    # connettore del Raspberry
    "J1": ("Connector_Generic:Conn_02x20_Odd_Even", "2x20", PI_HEADER, (40, 70)),
    # driver
    # simbolo dell'ULN2803A, componente montato TBD62083APG: stessa piedinatura (ADR-014)
    "U1": ("Transistor_Array:ULN2803A", "TBD62083APG", DIP18, (120, 70)),
    # protezione del 5 V
    "F1": ("Device:Polyfuse", "MF-R110", FUSE, (100, 40)),
    # rele' e morsetti. Due colonne da tre, come sul PCB: la prima (K1-K3) verso i morsetti del
    # bordo inferiore, la seconda (K4-K6) verso J5, J8 e J9
    "K1": (RELAY_SYMBOL, RELAY_MPN, RELAY, (200, 40)),
    "J2": ("Connector:Screw_Terminal_01x02", "LUCI CANCELLO", TB2, (245, 40)),
    "K2": (RELAY_SYMBOL, RELAY_MPN, RELAY, (200, 75)),
    "J3": ("Connector:Screw_Terminal_01x02", "CANCELLO AUTO", TB2, (245, 75)),
    "K3": (RELAY_SYMBOL, RELAY_MPN, RELAY, (200, 110)),
    "J4": ("Connector:Screw_Terminal_01x02", "CANCELLO PED", TB2, (245, 110)),
    "K4": (RELAY_SYMBOL, RELAY_MPN, RELAY, (290, 40)),
    "J5": ("Connector:Screw_Terminal_01x02", "CALDAIA", TB2, (335, 40)),
    "K5": (RELAY_SYMBOL, RELAY_MPN, RELAY, (290, 75)),
    "J8": ("Connector:Screw_Terminal_01x02", "AUX 1", TB2, (335, 75)),
    "K6": (RELAY_SYMBOL, RELAY_MPN, RELAY, (290, 110)),
    "J9": ("Connector:Screw_Terminal_01x02", "AUX 2", TB2, (335, 110)),
    # connettori di campo
    "J6": ("Connector:Screw_Terminal_01x03", "SONDA 1WIRE", TB3, (175, 230)),
    "J7": ("Connector:Screw_Terminal_01x06", "COMANDO LUCI", TB6, (280, 235)),
    # modulo rele' esterno della caldaia (modalita' C): +5V, HEATING, GND su puntalini 2,54
    "J10": ("Connector_Generic:Conn_01x03", "RELE ESTERNO", PIN_HEADER_3, (60, 230)),
    # pull-down sugli ingressi del driver, uno per canale
    "R1": ("Device:R", "10k", R_0805, (155, 40)),
    "R2": ("Device:R", "10k", R_0805, (155, 60)),
    "R3": ("Device:R", "10k", R_0805, (155, 80)),
    "R4": ("Device:R", "10k", R_0805, (155, 100)),
    "R5": ("Device:R", "10k", R_0805, (155, 120)),
    "R6": ("Device:R", "10k", R_0805, (155, 140)),
    "R7": ("Device:R", "10k", R_0805, (155, 160)),
    "R8": ("Device:R", "10k", R_0805, (155, 180)),
    # serie sul segnale verso il modulo rele' esterno della caldaia (modalita' C)
    "R9": ("Device:R", "100", R_0805, (115, 230)),
    # LED di presenza alimentazione
    "R11": ("Device:R", "1k", R_0805, (100, 60)),
    "D5": ("Device:LED", "PWR", LED_0805, (100, 72)),
    # bus 1-Wire
    "R12": ("Device:R", "4.7k", R_0805, (140, 195)),
    "R13": ("Device:R", "100", R_0805, (160, 195)),
    "D6": ("Device:D_TVS", "PESD3V3L1BA", SOD323, (140, 215)),
    # disaccoppiamento
    "C1": ("Device:C_Polarized", "470uF", CP_RADIAL, (70, 40)),
    "C2": ("Device:C", "10uF", C_0805, (85, 40)),
    "C3": ("Device:C", "100nF", C_0805, (85, 52)),
    "C4": ("Device:C", "100nF", C_0805, (70, 195)),
    # flag di alimentazione, servono solo a zittire l'ERC sui pin di potenza
    "PWR1": ("power:PWR_FLAG", "PWR_FLAG", "", (60, 25)),
    "PWR2": ("power:PWR_FLAG", "PWR_FLAG", "", (75, 25)),
    "PWR3": ("power:PWR_FLAG", "PWR_FLAG", "", (90, 25)),
    "PWR4": ("power:PWR_FLAG", "PWR_FLAG", "", (105, 25)),
}

# net per piedino. Tutto quello che non compare qui finisce in no-connect.
NETS: dict[str, dict[str, str]] = {
    # connettore del Raspberry: i pin da 1 a 20, piu' il 22 (GPIO25) e il 32 (GPIO12) dei canali 7 e 8
    "J1": {
        "1": "+3V3",
        "2": "+5V_PI",
        "4": "+5V_PI",
        "6": "GND",
        "7": "OW_DATA",
        "9": "GND",
        "11": "GPIO17",
        "12": "GPIO18",
        "13": "GPIO27",
        "14": "GND",
        "15": "GPIO22",
        "16": "GPIO23",
        "17": "+3V3",
        "18": "GPIO24",
        "20": "GND",
        "22": "GPIO25",
        "32": "GPIO12",
    },
    "F1": {"1": "+5V_PI", "2": "+5V"},
    "C1": {"1": "+5V", "2": "GND"},
    "C2": {"1": "+5V", "2": "GND"},
    "C3": {"1": "+5V", "2": "GND"},
    "C4": {"1": "+3V3", "2": "GND"},
    "U1": {
        "1": "GPIO17",
        "2": "GPIO22",
        "3": "GPIO27",
        "4": "GPIO18",
        "5": "GPIO23",
        "6": "GPIO24",
        "7": "GPIO25",
        "8": "GPIO12",
        "9": "GND",
        "10": "+5V",
        "18": "K1",
        "17": "K2",
        "16": "K3",
        "15": "K4",
        "14": "CTL1",
        "13": "CTL2",
        "12": "K5",
        "11": "K6",
    },
    # pull-down
    "R1": {"1": "GPIO17", "2": "GND"},
    "R2": {"1": "GPIO22", "2": "GND"},
    "R3": {"1": "GPIO27", "2": "GND"},
    "R4": {"1": "GPIO18", "2": "GND"},
    "R5": {"1": "GPIO23", "2": "GND"},
    "R6": {"1": "GPIO24", "2": "GND"},
    "R7": {"1": "GPIO25", "2": "GND"},
    "R8": {"1": "GPIO12", "2": "GND"},
    # serie sul segnale del modulo rele' esterno: GPIO18 -> R9 -> HEATING -> J10.2
    "R9": {"1": "GPIO18", "2": "HEATING"},
    # bobine e contatti dei sei canali. Finder 32.21 (SPST-NO): 11 comune, 14 contatto NA
    "K1": {"A1": "+5V", "A2": "K1", "11": "GATE_LIGHT_COM", "14": "GATE_LIGHT_NO"},
    "K2": {"A1": "+5V", "A2": "K2", "11": "AUTO_GATE_COM", "14": "AUTO_GATE_NO"},
    "K3": {"A1": "+5V", "A2": "K3", "11": "PED_GATE_COM", "14": "PED_GATE_NO"},
    "K4": {"A1": "+5V", "A2": "K4", "11": "BOILER_COM", "14": "BOILER_NO"},
    "K5": {"A1": "+5V", "A2": "K5", "11": "AUX1_COM", "14": "AUX1_NO"},
    "K6": {"A1": "+5V", "A2": "K6", "11": "AUX2_COM", "14": "AUX2_NO"},
    # alimentazione
    "R11": {"1": "+5V"},
    "D5": {"1": "GND"},
    # 1-Wire
    "R12": {"1": "+3V3", "2": "OW_DATA"},
    "R13": {"1": "OW_PROT", "2": "OW_DATA"},
    "D6": {"1": "OW_DATA", "2": "GND"},
    # morsetti
    "J2": {"1": "GATE_LIGHT_NO", "2": "GATE_LIGHT_COM"},
    "J3": {"1": "AUTO_GATE_NO", "2": "AUTO_GATE_COM"},
    "J4": {"1": "PED_GATE_NO", "2": "PED_GATE_COM"},
    "J5": {"1": "BOILER_NO", "2": "BOILER_COM"},
    "J8": {"1": "AUX1_NO", "2": "AUX1_COM"},
    "J9": {"1": "AUX2_NO", "2": "AUX2_COM"},
    "J6": {"1": "+3V3", "2": "GND", "3": "OW_PROT"},
    "J7": {"1": "+5V", "2": "GND", "3": "CTL1", "4": "CTL2"},
    # il segnale HEATING segue GPIO18, non il contatto di K4
    "J10": {"1": "+5V", "2": "HEATING", "3": "GND"},
    "PWR1": {"1": "+5V_PI"},
    "PWR2": {"1": "+5V"},
    "PWR3": {"1": "+3V3"},
    "PWR4": {"1": "GND"},
}

# connessioni disegnate con un filo vero, perche' i due componenti stanno uno sopra l'altro
LOCAL_WIRES = [
    ("R11", "2", "D5", "2"),
]


def main() -> None:
    sch = ksa.create_schematic("PodereBot IO")
    sch.set_paper_size("A3")
    sch.set_title_block(
        title="PodereBot IO rev C",
        date="2026-11-30",
        rev="C",
        company="Podere 739",
        comments={1: "Scheda HAT per Raspberry Pi 3 B+", 2: "SELV: nessuna rete sul PCB"},
    )

    for ref, (lib, value, footprint, pos) in PLACEMENT.items():
        sch.components.add(lib, ref, value, pos, footprint=footprint)

    # etichetta locale direttamente sul piedino: nessun filo, nessuna collisione
    for ref, pins in NETS.items():
        for pin, net in pins.items():
            position = sch.get_component_pin_position(ref, pin)
            if position is None:
                raise SystemExit(f"piedino {ref}.{pin} non trovato")
            sch.add_label(net, Point(position.x, position.y))

    for a, pa, b, pb in LOCAL_WIRES:
        sch.add_wire_between_pins(a, pa, b, pb)

    wired = {(ref, pin) for a, pa, b, pb in LOCAL_WIRES for ref, pin in ((a, pa), (b, pb))}

    # no-connect su tutto il resto
    for ref in PLACEMENT:
        for pin, position in sch.list_component_pins(ref):
            if pin in NETS.get(ref, {}) or (ref, pin) in wired:
                continue
            sch.no_connects.add((round(position.x, 2), round(position.y, 2)))

    sch.save(OUT)

    # R9 non si monta di default: serve solo per la caldaia in modalita' C con un modulo rele'
    # attivo alto. Il simbolo va marcato DNP, cosi' la BOM e il montaggio lo saltano.
    text = OUT.read_text(encoding="utf-8")
    anchor = text.index('(property "Reference" "R9"')
    dnp = text.rindex("(dnp no)", 0, anchor)
    text = text[:dnp] + "(dnp yes)" + text[dnp + len("(dnp no)") :]
    OUT.write_text(text, encoding="utf-8")

    # I PWR_FLAG servono solo all'ERC: fuori dal PCB e dalla BOM, altrimenti il controllo di
    # parita' del DRC li cerca sulla scheda.
    text = OUT.read_text(encoding="utf-8")
    text = re.sub(
        r'(\(lib_id "power:PWR_FLAG"\)(?:(?!\(lib_id ).)*?)\(in_bom yes\)(\s*)\(on_board yes\)',
        r"\1(in_bom no)\2(on_board no)",
        text,
        flags=re.S,
    )
    OUT.write_text(text, encoding="utf-8")
    print(f"scritto {OUT}")


if __name__ == "__main__":
    main()
