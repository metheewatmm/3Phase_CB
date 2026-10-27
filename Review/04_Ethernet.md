# 04 — Ethernet PHY (`ETH-xx`)

- **Sheets:** `ETHERNET.kicad_sch` (28 parts), plus the magjack RJ1 and its LED resistors on `RJ45&RECT`
- **Function:** IP101GRI 10/100 PHY in RMII mode with a 25 MHz crystal, connected to the ESP32-P4 EMAC. It shares RJ1 (LPJG0926HENL) with the PoE input. It carries the Modbus-TCP / data link.
- **Sources:** ESP32-P4 guideline §1.3.14 (Table 9, EMAC pin options) and §1.3.8 (strapping); LPJG0926HENL drawing. The IP101GRI datasheet is not in Resources, so PHY-internal behaviour is marked *Verify*.

## RMII pin map (as drawn)

| RMII signal | IP101GRI pin | P4 GPIO | Allowed P4 pins (Table 9) | OK? |
|---|---|---|---|---|
| CRS_DV | 19 | GPIO28 | 28 / 45 / 51 | ✓ |
| RXD0 | 18 | GPIO29 | 29 / 46 / 52 | ✓ |
| RXD1 | 17 | GPIO30 | 30 / 47 / 53 | ✓ |
| REF_CLK (50 MHz in) | 10 + 14 | GPIO50 (via R44 0 Ω) | 32 / 44 / 50 | ✓ |
| TX_EN | 5 | GPIO49 | 33 / 40 / 49 | ✓ |
| TXD0 | 9 | **GPIO34 (strap)** | 34 / 41 | ⚠ |
| TXD1 | 8 | **GPIO35 (BOOT strap)** | 35 / 42 | ✗ |
| MDC | 22 | GPIO31 | any (GPIO matrix) | ✓ |
| MDIO | 23 | GPIO52 | any | ✓ (R23 1.5 k pull-up) |
| PHY reset | 32 | GPIO51 | any | see ETH-02 |

## Register

| ID | Severity | Status | Title |
|---|---|---|---|
| ETH-01 | **Blocker** | Open | RMII TXD1 on GPIO35 (BOOT strap with button, pull-up and auto-program transistor); TXD0 on strap GPIO34 |
| ETH-02 | Minor | Open | PHY RESET pull resistors R37 and R38 both DNP: reset floats until firmware drives it |
| ETH-03 | Minor | Verify | REF_CLK: pin 14 (50M_CLKO) tied to pin 10 (50M_CLKI) and GPIO50; series R is 0 Ω |
| ETH-04 | Minor | Verify | PHY-side center tap (RJ1 pins 4/5) to C33 22 nF → GND (was F16) |
| ETH-05 | Minor | Open | PHY supply taken straight from `ESP_3V3` via R39 0 Ω, with no filtering |
| ETH-06 | Info | Open | Y2 25 MHz has no MPN/CL; C31/C32 20 pF unverified |
| ETH-07 | Info | Closed | Strap and LED configuration verified |

## Records

### ETH-01 · Blocker · Open — TXD on strapping pins
**Finding:** IP101GRI TXD1 (pin 8) is on net `GPIO35`. That net also carries SW1 (BOOT), R20 4.7 k pull-up, D10 ESD, Q7 (auto-program collector) and DNP caps C22/C34. GPIO35 selects SPI boot (1) vs. Joint Download (0) at reset. If the PHY's TXD input has an internal pull-down (common on PHYs; check the IP101GRI datasheet), the strap is pulled toward 0. The board could then boot into download mode instead of the application. Pressing BOOT or a DTR toggle during operation would also corrupt transmit data. Similarly, TXD0 is on GPIO34, which is also a strap pin (§1.3.8).
**Recommendation:** Use the alternate IO-MUX pins: **TXD0 → GPIO41, TXD1 → GPIO42** (optionally TX_EN → GPIO40, so the TX group sits together). GPIO39–44 are unused today: their root labels are unconnected. GPIO34/35 are then free for strap/BOOT only. Update the `ETH_*` labels and the firmware EMAC pin configuration together.
**Decision:** —

### ETH-02 · Minor · Open — PHY reset state
**Finding:** RESET_N (pin 32, net `GPIO51`) has R37 10 k up and R38 10 k down, and both are DNP. Until firmware configures GPIO51, the PHY reset floats.
**Recommendation:** Populate **R38 (pull-down)** to hold the PHY in reset until firmware releases it. That guarantees the straps are sampled after the clocks are stable. Alternatively populate R37 if the PHY should run without firmware control. Do not populate both: that makes a 1.65 V divider.
**Decision:** —

### ETH-03 · Minor · Verify — 50 MHz reference clock
**Finding:** With a 25 MHz crystal in RMII mode, the IP101GRI outputs 50 MHz on 50M_CLKO (pin 14). Here pin 14 is tied to 50M_CLKI (pin 10) and to the P4 RMII_CLK input GPIO50 (through R44 0 Ω). That matches the usual IP101GRI "clock-out" arrangement. The guideline recommends a series resistor on the RMII CLK line.
**Recommendation:** Confirm the pin-10/pin-14 loop in the IP101GRI datasheet. Change R44 to 22–33 Ω and place it at the PHY pin-14 end. Keep the clock trace short, with an unbroken ground reference (see SYS-01).

### ETH-04 · Minor · Verify — Center-tap termination (was POE-16 / F16)
**Finding:** The magjack PHY-side center taps (pins 4/5, common inside RJ1) go to C33 22 nF → GND. This is correct for a voltage-mode line driver. If the IP101GRI's driver needs center-tap bias, the taps would instead go to AVDD33 (current-mode).
**Recommendation:** Check the IP101GRI reference schematic and the Espressif ESP32-Ethernet-Kit (IP101GRI) for how they treat the center tap, and align with them.

### ETH-05 · Minor · Open — PHY supply filtering
**Finding:** PHY_3V3 = ESP_3V3 through R39 0 Ω, with 2 × 10 µF + 2 × 100 nF. ERC also warns that `PHY_3V3` is both a local and a global label.
**Recommendation:** Replace R39 with a ferrite bead (e.g. 600 Ω @ 100 MHz, ≥ 300 mA), keeping the 0 Ω option. Make `PHY_3V3` a single label type.

### ETH-06 · Info · Open — PHY crystal
Y2 has no MPN or CL, so C31/C32 20 pF can't be checked. Pick a ±50 ppm 25 MHz 3225 crystal (IEEE 802.3 requires ±100 ppm total), record it, and size the caps by C = 2·(CL − Cstray).

### ETH-07 · Info · Closed — Straps and LEDs
- Strap pulls: COL/RMII is pulled up by R25 (RMII mode) ✓. RXER/INTR32 pulled up by R27, CRS/LEDMOD by R29, TXER pulled down by R32. R26/R28/R30/R31/R33 are DNP alternates (no populated divider pairs).
- LEDs (checked against the LPJG0926HENL drawing):
  - Green: pin 15 anode → pin 16 cathode. Pin 15 = PHY_AD3/LED3 (strap pulled low by R35), and pin 16 → R40 510 Ω → GND, so the LED is active-high ✓.
  - Yellow: pin 17 anode → pin 18 cathode. Pin 17 = PHY_3V3, and pin 18 → R41 → PHY_AD0/LED0 (strap pulled high by R34), so the LED is active-low ✓.
- MDI protection: RCLAMP0524P (D8) flow-through on TD±/RD± ✓.
- Magjack: PoE+ rated, line-side 75 Ω Bob-Smith termination and 1 nF/2 kV are internal ✓.
- ISET: R36 6.2 k 1 % ✓. REGOUT: C29 100 nF + C30 10 µF.

**Decision:** 2026-10-26: accepted as designed.
