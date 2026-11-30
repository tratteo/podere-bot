# Netlist

Generato da `hardware/rev-c/scripts/netlist_table.py` (revisione C). Ogni riga elenca i piedini che stanno
sullo stesso net: e' la verifica del progetto elettrico, indipendente da come e' disegnato
lo schema.

| Net | Piedini |
|-----|---------|
| `+5V_PI` | F1.1, J1.2, J1.4 |
| `+5V` | C1.1, C2.1, C3.1, F1.2, J10.1, J7.1, K1.A1, K2.A1, K3.A1, K4.A1, K5.A1, K6.A1, R11.1, U1.10 |
| `+3V3` | C4.1, J1.1, J1.17, J6.1, R12.1 |
| `GND` | C1.2, C2.2, C3.2, C4.2, D5.1, D6.2, J1.14, J1.20, J1.6, J1.9, J10.3, J6.2, J7.2, R1.2, R2.2, R3.2, R4.2, R5.2, R6.2, R7.2, R8.2, U1.9 |
| `GPIO17` | J1.11, R1.1, U1.1 |
| `GPIO22` | J1.15, R2.1, U1.2 |
| `GPIO27` | J1.13, R3.1, U1.3 |
| `GPIO18` | J1.12, R4.1, R9.1, U1.4 |
| `GPIO23` | J1.16, R5.1, U1.5 |
| `GPIO24` | J1.18, R6.1, U1.6 |
| `GPIO25` | J1.22, R7.1, U1.7 |
| `GPIO12` | J1.32, R8.1, U1.8 |
| `K1` | K1.A2, U1.18 |
| `K2` | K2.A2, U1.17 |
| `K3` | K3.A2, U1.16 |
| `K4` | K4.A2, U1.15 |
| `K5` | K5.A2, U1.12 |
| `K6` | K6.A2, U1.11 |
| `CTL1` | J7.3, U1.14 |
| `CTL2` | J7.4, U1.13 |
| `OW_DATA` | D6.1, J1.7, R12.2, R13.2 |
| `OW_PROT` | J6.3, R13.1 |
| `AUTO_GATE_COM` | J3.2, K2.11 |
| `AUTO_GATE_NO` | J3.1, K2.14 |
| `AUX1_COM` | J8.2, K5.11 |
| `AUX1_NO` | J8.1, K5.14 |
| `AUX2_COM` | J9.2, K6.11 |
| `AUX2_NO` | J9.1, K6.14 |
| `BOILER_COM` | J5.2, K4.11 |
| `BOILER_NO` | J5.1, K4.14 |
| `GATE_LIGHT_COM` | J2.2, K1.11 |
| `GATE_LIGHT_NO` | J2.1, K1.14 |
| `HEATING` | J10.2, R9.2 |
| `Net-(D5-A)` | D5.2, R11.2 |
| `PED_GATE_COM` | J4.2, K3.11 |
| `PED_GATE_NO` | J4.1, K3.14 |

## Piedini non collegati

J1.10, J1.19, J1.21, J1.23, J1.24, J1.25, J1.26, J1.27, J1.28, J1.29, J1.3, J1.30, J1.31, J1.33, J1.34, J1.35, J1.36, J1.37, J1.38, J1.39, J1.40, J1.5, J1.8, J7.5, J7.6.

Sul connettore del Raspberry sono i pin non usati (SDA, SCL, UART, SPI e quelli oltre il
ventesimo tranne 22 e 32); J7.5 e J7.6 sul PCB non sono collegati a niente e servono solo
come punto di serraggio per il ponticello della modalita' B. I rele' 32.21 sono a un solo
contatto NA: non hanno piedini liberi.
