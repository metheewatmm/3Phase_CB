# BreakerPCB — Schematic Review Summary

| | |
|---|---|
| **Project** | PoE-powered smart breaker / power-quality monitor (ESP32-P4 + ADE9430) |
| **Review date** | 2026-10-26 (revision 1) |
| **Scope** | Every sheet in the `BreakerPCB.kicad_sch` hierarchy. Schematic only; the PCB is out of sync (SYS-02). The actuator stage is out of scope, apart from its 5 V supply. |
| **Method** | `kicad-cli` (10.0.7) netlist, BOM and ERC export; per-pin net tracing; datasheet checks against `Resources/` (ESP32-P4 HW guideline, TPS23731 + EVM, TI PoE PD guide, AMC3330, ADE9430, LPJG0926HENL). Items that need a datasheet not in `Resources/` are marked **Verify**. |
| **Verdict** | The architecture is sound. **Not ready for layout:** 9 blockers. Three of them (MCU-01/02/03) would leave the ESP32-P4 dead or damaged at first power-up. |

## System overview

The system is shown as two figures: the power tree (how energy flows) and the signal and data path (how measurements reach the network).

**Power tree.** PoE through the isolated flyback and USB VBUS are ORed onto `+5V`. That rail feeds the actuator and the 3.3 V buck, and the buck feeds the logic and the P4 core DC-DC.

| Figure 1 — Power tree |
|---|
| ![Power tree: PoE and USB sources ORed onto +5 V, then a 3.3 V buck and the ESP32-P4 core DC-DC](diagrams/power-tree.svg) |

**Signal and data path.** Mains voltage (through three AMC3330 isolated amplifiers) and four CTs feed the ADE9430. The ESP32-P4 reads it over SPI and serves the data as Modbus-TCP through the IP101GRI PHY and the same magjack that brings in PoE.

| Figure 2 — Signal and data path |
|---|
| ![Signal and data path: AMC3330 and CT inputs to the ADE9430, SPI to the ESP32-P4, RMII to the PHY and RJ45, USB-C debug](diagrams/signal-path.svg) |

Editable sources are in [`diagrams/`](diagrams/). Each figure has an `.html` source, and `generate_diagrams.py` regenerates all of them.

## How to use this record

- **Record ID** = `<PART>-<nn>`. IDs are never reused or renumbered; a finding that moves to another part keeps a "Moved" stub.

  | Prefix | Part | Detail file |
  |---|---|---|
  | `SYS` | System-level / cross-cutting | this file |
  | `POE` | PoE input + isolated flyback | [01_PoE_Flyback.md](01_PoE_Flyback.md) |
  | `PWR` | 5 V distribution, 3.3 V buck, core DC-DC | [02_Power_Distribution.md](02_Power_Distribution.md) |
  | `MCU` | ESP32-P4, flash, clock, reset/boot | [03_ESP32P4.md](03_ESP32P4.md) |
  | `ETH` | IP101GRI PHY, RMII, magjack data side | [04_Ethernet.md](04_Ethernet.md) |
  | `AFE` | Isolated voltage (AMC3330) and CT current front end | [05_AFE_Isolation.md](05_AFE_Isolation.md) |
  | `PQM` | ADE9430 metering and its interface | [06_PQ_Metering_ADE9430.md](06_PQ_Metering_ADE9430.md) |
  | `DBG` | USB-C, CH343P, boot/reset, headers | [07_USB_Debug.md](07_USB_Debug.md) |

- **Severity:**
  - **Blocker:** wrong or missing; the board won't work or will be damaged, or layout can't start.
  - **Major:** works poorly, out of spec, or a safety/reliability risk.
  - **Minor:** improvement or best practice.
  - **Info:** documentation or confirmation.
- **Status:**
  - **Open:** not yet addressed.
  - **Verify:** needs a datasheet or bench confirmation.
  - **Fixed:** changed in the schematic, awaiting re-check.
  - **Resolved / Closed:** confirmed in the netlist, or accepted as designed.
  - **Partially resolved**, **Moved**.
- **Closing a record:** fill in its **Decision** line in the detail file (date, what changed, why), update the status in the table below, and add a row to the [Resolution log](#resolution-log).

## Status dashboard (2026-10-26)

| Part | Blocker | Major | Minor | Info | Resolved / Closed |
|---|---|---|---|---|---|
| SYS | 1 | 1 | 2 | 2 | 1 |
| POE | 3 ¹ | 4 | 8 | 1 | 0 (POE-04 partial) |
| PWR | 0 | 2 | 4 | 1 | 1 |
| MCU | 3 | 2 | 4 | 3 | 1 |
| ETH | 1 | 0 | 4 | 2 | 1 |
| AFE | 1 | 3 | 3 | 3 | 3 |
| PQM | 1 | 0 | 3 | 3 | 1 |
| DBG | 0 | 0 | 3 | 2 | 1 |

¹ POE-03 and SYS-02 are the same item; it is counted once in the blocker list below.

## Blockers: fix before anything else

| ID | Finding | Fix (short) |
|---|---|---|
| [MCU-01](03_ESP32P4.md#mcu-01--blocker--open--core-rail-shorted-to-33-v) | `ESP_VDD_HP` is wired to `ESP_3V3` on ESP32P4_Bare (wire at x = 210.82). The P4 core (0.99–1.3 V) gets 3.3 V, and U2's output is tied to its input. | Remove the `ESP_3V3` label/wire; keep L2/R11/C13/C17 and VDD_HP_0..3 on `ESP_VDD_HP` only |
| [MCU-02](03_ESP32P4.md#mcu-02--blocker--open--chip_pu-floating) | U1 CHIP_PU is floating: its label is `CHIP_PU`, but the reset RC, button and auto-reset are on `ESP_EN` | Rename the label to `ESP_EN` |
| [MCU-03](03_ESP32P4.md#mcu-03--blocker--open--main-crystal-circuit) | Crystal load caps C53/C54 are 10 µF; Y1 has no frequency; R21/R22 have no footprint | 40 MHz ±10 ppm crystal, ~12–15 pF C0G caps |
| [ETH-01](04_Ethernet.md#eth-01--blocker--open--txd-on-strapping-pins) | RMII TXD1 is on GPIO35 (BOOT strap with button and auto-program); TXD0 on strap GPIO34 | Move TXD0/TXD1 to GPIO41/42 |
| [AFE-01](05_AFE_Isolation.md#afe-01--blocker--open--no-input-connectors) | No connectors for the mains voltage or CT inputs; no fuse or MOV | Add terminals, fuses, MOVs and CT jacks |
| [PQM-01](06_PQ_Metering_ADE9430.md#pqm-01--blocker--open--ac-coupling-values) | AMC→ADE AC-coupling C/R are blank, with no footprint | e.g. 10 µF X7R + 47 k 0.1 % |
| [POE-01](01_PoE_Flyback.md#poe-01--blocker--open--bulk-caps-on-0603-footprints) | 33 µF / 220 µF polarized bulk caps on 0603 | Real bulk parts; C71 ≥ 100 V |
| [POE-02](01_PoE_Flyback.md#poe-02--blocker--open--missing-footprints) / SYS-04 | 22 parts have no footprint (C84/C85 2 kV caps, R73, J3/J4, D23, R21/R22, PQM coupling parts, …) | Assign footprints |
| SYS-02 (= POE-03) | PCB is out of sync with the schematic | Update the PCB after the fixes above, with "re-link by reference" off |

## Top Major items

| ID | Finding |
|---|---|
| [PWR-01](02_Power_Distribution.md#pwr-01--major--open--chip-inductors-on-switching-regulators) | Both buck inductors are 0603 chip inductors and will saturate |
| [PWR-03](02_Power_Distribution.md#pwr-03--major--open--poe-oring-mosfet-thermal) | The PoE ORing MOSFET is a SOT-23 AO3401A carrying up to ~4 A (≈1 W) |
| [MCU-04](03_ESP32P4.md#mcu-04--major--open--battery-path) | R43 0 Ω bypasses D7: the backup cell back-feeds 3.3 V, or 3.3 V charges the cell |
| [AFE-02](05_AFE_Isolation.md#afe-02--major--open--divider-resistor-rating) | 0805 divider resistors on mains are not surge or creepage rated |
| [AFE-03](05_AFE_Isolation.md#afe-03--major--open--amc3330-low-side-dcdc-decoupling) | The AMC3330 DCDC_IN 100 nF is missing (it was placed on DCDC_OUT instead) |
| [AFE-07](05_AFE_Isolation.md#afe-07--major--open--isolation-layout-prerequisites) / SYS-01 | Mains creepage, plus Espressif's ≥ 4-layer recommendation, against the current 2-layer board |
| [POE-05](01_PoE_Flyback.md#poe-05--major--open--c71-voltage-rating), [POE-06](01_PoE_Flyback.md#poe-06--major--verify--rcd-clamp-margin), [POE-09](01_PoE_Flyback.md#poe-09--major--open--output-power-budget) | C71 rating, flyback clamp margin vs Q6 150 V, current-limit margin with the actuator load |

## System-level records (`SYS-xx`)

### SYS-01 · Major · Open — Layer count
**Finding:** `BreakerPCB.kicad_pcb` is 2-layer. The ESP32-P4 guideline (§1.4) says "use at least a four-layer PCB design", with an unbroken GND plane on layer 2. On top of that, the board carries 50 MHz RMII, a 248 kHz flyback, and mains with reinforced isolation.
**Recommendation:** Decide the stack-up (4-layer: SIG / GND / PWR / SIG) before re-syncing the PCB. Plan three zones: mains/HV, PoE primary, and low-voltage. Define the isolation slots (AFE-07, POE barrier).
**Decision:** —

### SYS-02 · Blocker · Open — PCB out of sync (was F3 / POE-03)
**Finding:** Most PoE parts are missing from the PCB, and refs such as U5, D4 and J5 on the PCB belong to old, unrelated parts.
**Recommendation:** Clear the blockers above first. Then run *Update PCB from Schematic* with "re-link footprints by reference" **off**, and re-run DRC with `--schematic-parity`.
**Decision:** —

### SYS-03 · Minor · Open — Global label namespace (was F8 / POE-08)
**Finding:**
- The isolated 57 V domain uses generic global labels: `VDD`, `VSS`, `VCC`, `VB`, `CP`, `CS`, `SS`, `UV`, `VREG`, `VOUT`. A future `VDD` label anywhere would short logic to PoE primary.
- Several nets also carry two names, e.g. `GPIO7`/`ESP_I2C_SDA`, `GPIO15`/`ADE_MOSI`, `GPIO24`/`USB1P1_N` (ERC `multiple_net_names`, 10 cases).

**Recommendation:** Rename the PoE labels to `POE_VDD`, `POE_VSS`, `FLY_VCC`, …, or make them hierarchical. Keep one name per net (prefer the functional name).
**Decision:** —

### SYS-04 · Info · Open — Missing footprints and values (consolidated)
These parts have no footprint:
- R21, R22 (MCU-03)
- C84, C85, R73, D23, J3, J4 (POE-02)
- R71, R14 (both DNP)
- C120, C121, C124, C125, C128, C129, R134, R135, R138, R139, R142, R143 (PQM-01)

These parts have no value: the PQM-01 parts and R14. None of the passives carry a part number, so the BOM cannot be ordered as-is.

### SYS-05 · Minor · Open — Actuator interface not defined
**Finding:** No GPIO, driver or connector is assigned to the breaker actuator yet. Only the `+5V` rail exists.
**Recommendation:** When it is added:
- Use a non-strap GPIO with a hardware pull-down, so the breaker does not move during reset or boot.
- Use a driver with a flyback diode, plus local bulk capacitance.
- Gate actuation on "PoE present" (POE-17, PWR-05).
- Budget its peak current against POE-09 and PWR-03.

### SYS-06 · Info · Closed — ERC baseline
248 ERC violations on 2026-10-26:
- 193 `pin_to_pin` warnings, mostly from LCSC symbols with `unspecified` pins.
- 7 `pin_to_pin` errors (U13 symbol pin types; PQM-02).
- 6 `power_pin_not_driven` (missing PWR_FLAGs, POE-13 and PWR-06; on U1 these appear because of the MCU-01 merge and the floating VDD_USBPHY), plus 1 `pin_not_driven` (CHIP_PU; MCU-02).
- 17 `isolated_pin_label` (unconnected AC inputs and unused GPIO labels).
- 10 `multiple_net_names` (SYS-03, MCU-01).
- Off-grid, dangling and symbol-mismatch warnings.

**Decision:** 2026-10-26: recorded as the baseline. After the fixes, the target is 0 errors, with every remaining warning explained.

## Resolution log

| Date | ID | Status change | Decision / reason | Verified by |
|---|---|---|---|---|
| 2026-10-26 | POE-04 | Open → Partially resolved | R71 (1 MΩ across the PoE isolation barrier) is now DNP, which removes the hipot stress path. R73 (Earth↔GND) is still pending. | Netlist export 2026-10-26 |
| 2026-10-26 | AFE-09 | → Resolved | AMC3330 HGND now tied to the INN side of Rsns, as AMC3330 §7.4 requires (design-notes item 1) | Netlist export 2026-10-26 |
| 2026-10-26 | AFE-10 | → Resolved | `x_HLDO_OUT` label typo fixed; HLDO caps now connected (design-notes item 2) | Netlist export 2026-10-26 |
| 2026-10-26 | AFE-08 | → Closed | Divider scaling 3 × 220 k + 1 k gives ADE half-scale at 230 Vrms; accepted | Calculation in 05 |
| 2026-10-26 | PWR-07 | → Closed | 3.3 V load ≈ 0.65 A, within the TPS62933's 3 A | Calculation in 02 |
| 2026-10-26 | MCU-12 | → Closed | VDD_USBPHY / VDD_MIPI_DPHY floating is allowed by the guideline when unused | ESP32-P4 guideline §1.3.2 |
| 2026-10-26 | ETH-07, PQM-07, DBG-05 | → Closed | Strap, LED, pin and decoupling configuration match the datasheets | See the detail files |
| 2026-10-26 | SYS-06 | → Closed | ERC baseline recorded | `kicad-cli sch erc` |

## Suggested fix order

1. **MCU-01, MCU-02, MCU-03** (P4 survives and boots), then **ETH-01** (boot strap clean, Ethernet TX works).
2. **AFE-01, PQM-01, AFE-03** (the metering chain is complete).
3. **POE-01, POE-02, POE-05, PWR-01, PWR-03, MCU-04** (part selection and footprints).
4. **SYS-01** (stack-up decision), then **SYS-02** (PCB re-sync), then ERC/DRC clean-up (PQM-02, POE-13, PWR-06, SYS-03).
5. Bring-up checks: POE-06 (drain voltage), ETH-03/04, PQM-05 (phase calibration), PQM-06.

## Not covered / limits

- No PCB, EMC, thermal or creepage measurement (the PCB is out of sync), and no SPICE.
- The IP101GRI, TPS62933, TLV62569, CH343P and Würth 749119550 datasheets were not in `Resources/`. Points that depend on them are marked **Verify**.
- Files outside the hierarchy (`ESP32P4.kicad_sch`, `Interface.kicad_sch`, `TypeSel.kicad_sch`, `_autosave-Interface.kicad_sch`) were ignored.
- The actuator stage and the firmware (Modbus-TCP) are out of scope, except for the hardware hooks noted in SYS-05 and POE-17.
