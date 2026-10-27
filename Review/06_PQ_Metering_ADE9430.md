# 06 — Power-quality metering, ADE9430 (`PQM-xx`)

- **Sheet:** `AFE/PQM.kicad_sch` (45 parts)
- **Function:** ADE9430 (U13), 7 channels (VA/VB/VC from the AMC3330 outputs, IA/IB/IC/IN from CTs), 24.576 MHz oscillator U14, SPI to the ESP32-P4. Firmware reads PQ data and serves it over Modbus-TCP.
- **Source:** ADE9430 datasheet Rev. 0 (`Resources/ade9430.pdf`): pin table, specifications, ±1 V differential / ±0.6 V per-pin input limits

## ESP32-P4 interface

| ADE9430 pin | Net | P4 GPIO | Series / pull |
|---|---|---|---|
| 37 SCLK | ADE_SCLK | GPIO14 | R149 33 Ω |
| 38 MISO | ADE_MISO | GPIO16 | R150 33 Ω |
| 39 MOSI | ADE_MOSI | GPIO15 | — |
| 40 SS | ADE_CS | GPIO17 | R152 10 k pull-up |
| 6 RESET | ADE_RESET | GPIO11 | R146 10 k pull-up, C139 100 nF |
| 31 IRQ0 | ADE_IRQ0 | GPIO18 | R151 10 k series |
| 32 IRQ1 | ADE_IRQ1 | GPIO19 | R153 10 k series |
| 35 CF3/ZX | ADE_ZX | GPIO12 | — |
| 36 CF4/DREADY | ADE_DREADY | GPIO13 | — |
| 33/34 CF1/CF2 | NC | — | see PQM-04 |

None of these are strap pins ✓.

## Register

| ID | Severity | Status | Title |
|---|---|---|---|
| PQM-01 | **Blocker** | Open | Voltage-channel AC-coupling parts (C120–C129, R134–R143) have no value and no footprint |
| PQM-02 | Minor | Open | U13 symbol pin types cause 7 ERC errors (power-output conflicts) |
| PQM-03 | Minor | Open | ADE9430 VDD shares the digital 3.3 V rail; 10 µF is in 0402 |
| PQM-04 | Minor | Open | CF1/CF2 energy-pulse outputs have no test points |
| PQM-05 | Info | Open | Phase matching between V and I paths must be calibrated |
| PQM-06 | Info | Verify | Oscillator stability vs. the ±30 ppm CLKIN spec |
| PQM-07 | Info | Closed | Pin strapping and decoupling verified against the datasheet |

## Records

### PQM-01 · Blocker · Open — AC-coupling values
**Finding:** Each AMC3330 output (common mode 1.44 V) goes through a coupling capacitor C120/C121 (and C124/125, C128/129), then to bias resistors R134/R135 (and R138/139, R142/143) to GND, then R136/R137 1 k + C122/C123 22 nF to VAP/VAN. AC coupling is the right approach, because the ADE pins must stay within ±0.6 V of GND. However, all six caps and six resistors are still `C`/`R` with no footprint.
**Constraints:**
- AMC3330 R_LOAD ≥ 1 kΩ. Above ~7 kHz, C122 shorts, so each output sees R134 ∥ 1 kΩ. Hence R134 ≥ ~20 kΩ keeps the load at ≈ 1 kΩ.
- The high-pass corner must be ≪ 50 Hz to limit phase error: f = 1/(2π·R134·C120). For example, 47 kΩ with 10 µF gives 0.34 Hz, a phase lead of ≈ 0.39° at 50 Hz (calibratable, PQM-05).
- C120 sees 1.44 V DC: X7R, ≥ 10 V, 0805, both legs matched.

**Recommendation:** R134…R143 = 47 kΩ 0.1 % 0603, C120…C129 = 10 µF X7R 0805 (or the 22 µF / 10 k pair from the design notes, if the 909 Ω high-frequency load is accepted). Assign footprints.
**Decision:** —

### PQM-02 · Minor · Open — ERC noise from the symbol
**Finding:** `p4_devkit:ADE9430ACPZ_ADI` declares DGND, REFGND, AGND, GND, EPAD and NC1/NC2 as *power output*. When tied together they produce 7 `pin_to_pin` errors. Electrically the connections are right: the datasheet says to tie all grounds together at one point, and that NC pins are "recommended to tie to ground".
**Recommendation:** Edit the library symbol: ground pins to `power_in`, NC1/NC2 to `passive` (keep them tied to GND). This makes the ERC clean so that real errors stand out.

### PQM-03 · Minor · Open — ADE supply
**Finding:** VDD (pin 27) is on `ESP_3V3` with C119 0.1 µF + C132 10 µF. The rail is shared with the P4 core DC-DC input and the PHY. C132 is a 10 µF part in 0402, whose effective capacitance at 3.3 V bias is low.
**Recommendation:** Add a ferrite bead + 10 µF (0603/0805) local filter for U13 VDD and the three AMC3330 VDD pins (an "AFE_3V3" net). Keep the ADE/AMC low-side ground as a quiet region joined to digital ground at one point near U13.

### PQM-04 · Minor · Open — CF outputs
CF1/CF2 (pins 33/34) are the calibrated energy-pulse outputs used to test meter accuracy against a reference meter. Add test points, or an LED + resistor on CF1, now. They are free, and useful for the project's accuracy validation.

### PQM-05 · Info · Open — Phase matching (firmware/calibration)
The voltage path has, beyond the shared 1 k/22 nF pole (≈ 7.2 kHz, matched to the current path), an extra AMC input pole (≈ 6.3 kHz, ≈ 0.45° lag at 50 Hz), the AMC3330 group delay, and the AC-coupling lead (PQM-01). The CT adds its own phase error. Calibrate xPHCAL per phase at PF = 0.5, and record the procedure in firmware notes.

### PQM-06 · Info · Verify — Clock accuracy
U14 ASTX-H11-24.576MHZ-T drives CLKIN through R147 33 Ω; OE is tied high and CLKOUT is NC. The ADE spec assumes 24.576 MHz ±30 ppm, so confirm the ASTX-H11 stability grade. ✓ otherwise.

### PQM-07 · Info · Closed — Pin configuration
Verified against the datasheet pin table:
- PULL_HIGH (1) → VDD ✓. PM0/PM1 → GND (normal mode) ✓. NC1/NC2 → GND ✓. All grounds and EPAD → GND ✓.
- DVDDOUT, AVDDOUT, REF each have 4.7 µF + 0.1 µF ✓.
- RESET has a pull-up and RC; the ≥ 1 µs pulse is met ✓.
- IRQ0/IRQ1 are push-pull outputs, so the 10 k series resistors are harmless.
- Current inputs: 22 nF on each pin to GND, symmetric ✓.

**Decision:** 2026-10-26: accepted as designed.
