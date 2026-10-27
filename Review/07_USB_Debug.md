# 07 — USB, UART and debug (`DBG-xx`)

- **Sheets:** `USBtoUART.kicad_sch` (17 parts); the USB-C connectors J1/J2 on `Power.kicad_sch`; buttons and ESD on the root sheet
- **Function:**
  - **J1 (USB0):** CH343P USB-UART → UART0 (GPIO37 TX / GPIO38 RX), with DTR/RTS auto-program of EN and GPIO35.
  - **J2 (USB1):** native ESP32-P4 USB-Serial-JTAG on GPIO24/25.
  - Both VBUS inputs can also power the board (PWR sheet).
- **Source:** ESP32-P4 guideline §1.3.6 (UART), §1.3.8 (strapping), §1.3.12 (USB)

## Register

| ID | Severity | Status | Title |
|---|---|---|---|
| DBG-01 | Minor | Open | No ESD protection on D+/D− at J1 and J2 |
| DBG-02 | Minor | Open | GPIO24/25 USB lines: no 22–33 Ω series resistors, and stubbed to header J12 |
| DBG-03 | Minor | Open | USB-C shells (S1) tied straight to GND |
| DBG-04 | Info | Open | CLAUDE.md describes parts that are no longer in the schematic |
| DBG-05 | Info | Closed | CH343P supply, UART crossover and auto-program circuit verified |

## Records

### DBG-01 · Minor · Open — USB data-line ESD
**Finding:** `USB_DBG_P/N` (J1 → CH343P) and `GPIO24/25` (J2 → P4) have no ESD devices. Only VBUS has TVS (D1/D2). These ports are touched by hand during commissioning in a switchboard.
**Recommendation:** Add a low-capacitance 2-line array (e.g. USBLC6-2SC6 or ESD5V3U2U) at each connector.

### DBG-02 · Minor · Open — Native USB routing
**Finding:** The guideline recommends 22/33 Ω series resistors (and optional caps) near the chip on the FS USB pins. J2's D+/D− (GPIO25/24) go straight to the chip and also branch to J12 pins 27/28.
**Recommendation:** Add 22 Ω series resistors near U1. Remove GPIO24/25 from J12, or isolate them with DNP 0 Ω links, so the header is not a stub on the USB pair.

### DBG-03 · Minor · Open — Connector shield
The J1/J2 `SHIELD` pins go to GND directly. For a board in a metal enclosure, a 1 MΩ ∥ 4.7 nF network from shield to GND (or to Earth) gives better ESD and EMC behaviour. Optional.

### DBG-04 · Info · Open — Stale project notes
`CLAUDE.md` says USBtoUART contains a CH334F hub and an FSUSB42 mux, and that Power contains the MP1658 and DIO7003. The current schematic has only the CH343P, two separate USB-C ports, a TPS62933 and a TLV62569. Update the notes so future reviews don't look for removed parts.

### DBG-05 · Info · Closed — Verified
- CH343P: VDD5 = V3 = VIO = ESP_3V3. This is the documented 3.3 V-only supply mode, so V3 must be tied to VDD5, and it is ✓. VBUS (pin 9) senses USB0_5V ✓. Decoupling 2 × 1 µF + 100 nF ✓.
- UART crossover: CH343 TXD (pin 4) → GPIO38 (U0RXD), CH343 RXD (pin 5) ← GPIO37 (U0TXD) ✓.
- Auto-program circuit: Q5 has base ← DTR (R18), emitter ← RTS, collector → ESP_EN. Q7 has base ← RTS (R17), emitter ← DTR, collector → GPIO35. This is the standard Espressif two-transistor circuit ✓. It only works once MCU-02 connects ESP_EN to CHIP_PU.
- Buttons: SW1 BOOT → GPIO35, SW2 RESET → ESP_EN, each with ESD diodes D10/D9 ✓.

**Decision:** 2026-10-26: accepted as designed.
