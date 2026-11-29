"""Genera lo schema KiCad della scheda PodereBot IO.

Lo schema e' una rete di etichette: ogni piedino dei componenti porta una linea corta e
un'etichetta globale col nome del net, cosi' la connettivita' e' esplicita e verificabile
senza dipendere dal tracciamento dei fili. Le poche connessioni locali (resistenza + LED)
sono fili veri.

Uso:
    .venv/Scripts/python.exe generate.py

Lo script sovrascrive poderebot-io.kicad_sch: se lo schema e' stato modificato a mano in
KiCad, non rilanciarlo. Vale come generatore della revisione A, non come sincronizzatore.
"""

from __future__ import annotations

import os
from pathlib import Path

KICAD_SYMBOLS = Path(r"C:\Users\matteo\AppData\Local\Programs\KiCad\10.0\share\kicad\symbols")
os.environ.setdefault("KICAD_SYMBOL_DIR", str(KICAD_SYMBOLS))

import kicad_sch_api as ksa
from kicad_sch_api.core.types import Point

OUT = Path(__file__).with_name("poderebot-io.kicad_sch")

# ---------------------------------------------------------------- componenti

R_0805 = "Resistor_SMD:R_0805_2012Metric"
C_0805 = "Capacitor_SMD:C_0805_2012Metric"
CP_RADIAL = "Capacitor_THT:CP_Radial_D8.0mm_P3.50mm"
LED_0805 = "LED_SMD:LED_0805_2012Metric"
DIP18 = "Package_DIP:DIP-18_W7.62mm"
TB2 = "TerminalBlock:TerminalBlock_MaiXu_MX126-5.0-02P_1x02_P5.00mm"
TB3 = "TerminalBlock:TerminalBlock_MaiXu_MX126-5.0-03P_1x03_P5.00mm"
TB6 = "TerminalBlock:TerminalBlock_MaiXu_MX126-5.0-06P_1x06_P5.00mm"
PI_HEADER = "Connector_PinSocket_2.54mm:PinSocket_2x20_P2.54mm_Vertical"
RELAY = "Relay_THT:Relay_SPST_SANYOU_SRD_Series_Form_A"
FUSE = "Fuse:Fuse_Bourns_MF-RG1100"
SOD323 = "Diode_SMD:D_SOD-323"

PLACEMENT = {
    # connettore del Raspberry
    "J1": ("Connector_Generic:Conn_02x20_Odd_Even", "2x20", PI_HEADER, (40, 70)),
    # driver
    "U1": ("Transistor_Array:ULN2803A", "ULN2803A", DIP18, (120, 70)),
    # protezione del 5 V
    "F1": ("Device:Polyfuse", "1.1A", FUSE, (100, 40)),
    # relè e morsetti, una riga per canale
    "K1": ("Relay:SANYOU_SRD_Form_A", "SRD-05VDC-SL-A", RELAY, (215, 45)),
    "J2": ("Connector:Screw_Terminal_01x02", "LUCI CANCELLO", TB2, (255, 45)),
    "K2": ("Relay:SANYOU_SRD_Form_A", "SRD-05VDC-SL-A", RELAY, (215, 85)),
    "J3": ("Connector:Screw_Terminal_01x02", "CANCELLO AUTO", TB2, (255, 85)),
    "K3": ("Relay:SANYOU_SRD_Form_A", "SRD-05VDC-SL-A", RELAY, (215, 125)),
    "J4": ("Connector:Screw_Terminal_01x02", "CANCELLO PED", TB2, (255, 125)),
    "K4": ("Relay:SANYOU_SRD_Form_A", "SRD-05VDC-SL-A", RELAY, (215, 165)),
    "J5": ("Connector:Screw_Terminal_01x02", "CALDAIA", TB2, (255, 165)),
    # connettori di campo
    "J6": ("Connector:Screw_Terminal_01x03", "SONDA 1WIRE", TB3, (175, 205)),
    "J7": ("Connector:Screw_Terminal_01x06", "COMANDO LUCI", TB6, (255, 215)),
    # pull-down sugli ingressi dell'ULN
    "R1": ("Device:R", "10k", R_0805, (155, 45)),
    "R2": ("Device:R", "10k", R_0805, (155, 70)),
    "R3": ("Device:R", "10k", R_0805, (155, 95)),
    "R4": ("Device:R", "10k", R_0805, (155, 120)),
    "R5": ("Device:R", "10k", R_0805, (155, 145)),
    "R6": ("Device:R", "10k", R_0805, (155, 170)),
    # LED di stato dei canali
    "R7": ("Device:R", "470", R_0805, (190, 40)),
    "D1": ("Device:LED", "LED", LED_0805, (190, 52)),
    "R8": ("Device:R", "470", R_0805, (190, 80)),
    "D2": ("Device:LED", "LED", LED_0805, (190, 92)),
    "R9": ("Device:R", "470", R_0805, (190, 120)),
    "D3": ("Device:LED", "LED", LED_0805, (190, 132)),
    "R10": ("Device:R", "470", R_0805, (190, 160)),
    "D4": ("Device:LED", "LED", LED_0805, (190, 172)),
    # LED di presenza alimentazione
    "R11": ("Device:R", "1k", R_0805, (100, 60)),
    "D5": ("Device:LED", "PWR", LED_0805, (100, 72)),
    # bus 1-Wire
    "R12": ("Device:R", "4.7k", R_0805, (140, 195)),
    "R13": ("Device:R", "100", R_0805, (160, 195)),
    "D6": ("Device:D_TVS", "PESD5V0S1BA", SOD323, (140, 215)),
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
    # connettore del Raspberry: solo i pin da 1 a 20 sono cablati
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
        "9": "GND",
        "10": "+5V",
        "18": "K1",
        "17": "K2",
        "16": "K3",
        "15": "K4",
        "14": "CTL1",
        "13": "CTL2",
    },
    # pull-down
    "R1": {"1": "GPIO17", "2": "GND"},
    "R2": {"1": "GPIO22", "2": "GND"},
    "R3": {"1": "GPIO27", "2": "GND"},
    "R4": {"1": "GPIO18", "2": "GND"},
    "R5": {"1": "GPIO23", "2": "GND"},
    "R6": {"1": "GPIO24", "2": "GND"},
    # bobine, contatti e LED dei quattro canali
    "K1": {"1": "+5V", "2": "K1", "3": "GATE_LIGHT_NO", "5": "GATE_LIGHT_COM"},
    "K2": {"1": "+5V", "2": "K2", "3": "AUTO_GATE_NO", "5": "AUTO_GATE_COM"},
    "K3": {"1": "+5V", "2": "K3", "3": "PED_GATE_NO", "5": "PED_GATE_COM"},
    "K4": {"1": "+5V", "2": "K4", "3": "BOILER_NO", "5": "BOILER_COM"},
    "R7": {"1": "+5V"},
    "R8": {"1": "+5V"},
    "R9": {"1": "+5V"},
    "R10": {"1": "+5V"},
    "D1": {"1": "K1"},
    "D2": {"1": "K2"},
    "D3": {"1": "K3"},
    "D4": {"1": "K4"},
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
    "J6": {"1": "+3V3", "2": "GND", "3": "OW_PROT"},
    "J7": {"1": "+5V", "2": "GND", "3": "CTL1", "4": "CTL2"},
    "PWR1": {"1": "+5V_PI"},
    "PWR2": {"1": "+5V"},
    "PWR3": {"1": "+3V3"},
    "PWR4": {"1": "GND"},
}

# connessioni disegnate con un filo vero, perche' i due componenti stanno uno sopra l'altro
LOCAL_WIRES = [
    ("R7", "2", "D1", "2"),
    ("R8", "2", "D2", "2"),
    ("R9", "2", "D3", "2"),
    ("R10", "2", "D4", "2"),
    ("R11", "2", "D5", "2"),
]

def main() -> None:
    sch = ksa.create_schematic("PodereBot IO")
    sch.set_paper_size("A3")
    sch.set_title_block(
        title="PodereBot IO",
        date="2026-11-29",
        rev="A",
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
    print(f"scritto {OUT}")


if __name__ == "__main__":
    main()
