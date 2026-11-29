# Netlist

Generato da `hardware/scripts/netlist_table.py`. Ogni riga elenca i piedini che stanno
sullo stesso net: e' la verifica del progetto elettrico, indipendente da come e' disegnato
lo schema.

| Net | Piedini |
|-----|---------|
| `+5V_PI` | F1.1, J1.2, J1.4, PWR1.1 |
| `+5V` | C1.1, C2.1, C3.1, F1.2, J7.1, K1.1, K2.1, K3.1, K4.1, PWR2.1, R10.1, R11.1, R7.1, R8.1, R9.1, U1.10 |
| `+3V3` | C4.1, J1.1, J1.17, J6.1, PWR3.1, R12.1 |
| `GND` | C1.2, C2.2, C3.2, C4.2, D5.1, D6.2, J1.14, J1.20, J1.6, J1.9, J6.2, J7.2, PWR4.1, R1.2, R2.2, R3.2, R4.2, R5.2, R6.2, U1.9 |
| `GPIO17` | J1.11, R1.1, U1.1 |
| `GPIO22` | J1.15, R2.1, U1.2 |
| `GPIO27` | J1.13, R3.1, U1.3 |
| `GPIO18` | J1.12, R4.1, U1.4 |
| `GPIO23` | J1.16, R5.1, U1.5 |
| `GPIO24` | J1.18, R6.1, U1.6 |
| `K1` | D1.1, K1.2, U1.18 |
| `K2` | D2.1, K2.2, U1.17 |
| `K3` | D3.1, K3.2, U1.16 |
| `K4` | D4.1, K4.2, U1.15 |
| `CTL1` | J7.3, U1.14 |
| `CTL2` | J7.4, U1.13 |
| `OW_DATA` | D6.1, J1.7, R12.2, R13.2 |
| `OW_PROT` | J6.3, R13.1 |
| `AUTO_GATE_COM` | J3.2, K2.5 |
| `AUTO_GATE_NO` | J3.1, K2.3 |
| `BOILER_COM` | J5.2, K4.5 |
| `BOILER_NO` | J5.1, K4.3 |
| `GATE_LIGHT_COM` | J2.2, K1.5 |
| `GATE_LIGHT_NO` | J2.1, K1.3 |
| `Net-(D1-A)` | D1.2, R7.2 |
| `Net-(D2-A)` | D2.2, R8.2 |
| `Net-(D3-A)` | D3.2, R9.2 |
| `Net-(D4-A)` | D4.2, R10.2 |
| `Net-(D5-A)` | D5.2, R11.2 |
| `PED_GATE_COM` | J4.2, K3.5 |
| `PED_GATE_NO` | J4.1, K3.3 |

## Piedini non collegati

J1.10, J1.19, J1.21, J1.22, J1.23, J1.24, J1.25, J1.26, J1.27, J1.28, J1.29, J1.3, J1.30, J1.31, J1.32, J1.33, J1.34, J1.35, J1.36, J1.37, J1.38, J1.39, J1.40, J1.5, J1.8, J7.5, J7.6, U1.11, U1.12, U1.7, U1.8.

Sul connettore del Raspberry sono i pin oltre il ventesimo e i collegamenti di
servizio (SDA, SCL, UART, SPI); sull'ULN sono i due canali di riserva.
