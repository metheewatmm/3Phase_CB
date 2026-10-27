# 05 — Isolated analog front end (`AFE-xx`)

- **Sheet:** `AFE.kicad_sch` (92 parts)
- **Function:**
  - **Voltage:** three L–N resistive dividers → AMC3330 reinforced isolated amplifiers (U9/U11/U12, integrated isolated DC/DC) → `OUTxP/N` → PQM sheet.
  - **Current:** four CT inputs (A, B, C, N) with on-board burden → RC anti-alias → ADE9430. The CTs themselves provide the isolation.
- **Sources:** AMC3330 datasheet SBASA34B (`Resources/amc3330.pdf`) §5, §7.2, §7.4; ADE9430 datasheet Rev. 0 (`Resources/ade9430.pdf`); earlier design notes [`../AFE_AMC3330_to_ADE9430.pdf`](../AFE_AMC3330_to_ADE9430.pdf)

## Signal chain and scaling (phase A, as drawn)

| Figure 3 — AFE signal chain, phase A |
|---|
| ![Phase A analog chain: line input, divider and Rsns, AMC3330, AC coupling and anti-alias into the ADE9430; CT secondary, split burden and a matched anti-alias into the same ADE9430](diagrams/afe-chain.svg) |

How the voltage chain is wired:
- AC_AP → R95 → R97 → R98 (3 × 220 k, 0805) → Rsns R96 1 k → A_HGND ← R101 ← R100 ← R99 ← AC_AN. The AMC3330 HGND pins (2 and 8) tie to the A_HGND end of Rsns.
- The voltage across Rsns enters the AMC3330 through R104/R105 (0 Ω) and R102/R103 (2.2 k), with C93 4.7 nF differential.
- The isolated output OUTAP/OUTAN goes to the PQM sheet (see 06).

| Quantity | Value | Limit | OK? |
|---|---|---|---|
| Divider ratio | 1 k / 1321 k = 7.57 × 10⁻⁴ | — | |
| V_SNS at 230 Vrms (325 Vpk) | 0.246 Vpk | AMC linear FSR ±1 V, clip ±1.25 V | ✓ (25 % of FSR) |
| AMC output (×2), differential | 0.49 Vpk | ADE9430 full scale ±1 V (gain 1) | ✓ ≈ half scale, as the ADE spec intends |
| Each ADE pin after AC-coupling | ±0.25 V | ±0.6 V to GND | ✓ |
| Line voltage at ADE full scale | ≈ 663 Vpk ≈ 469 Vrms | swell headroom | ✓ |
| Divider dissipation | 230² / 1.321 M ≈ 40 mW total, 6.7 mW per resistor | 0805 ≈ 125 mW | ✓ |
| Continuous voltage per 220 k | ≈ 38 Vrms / 54 Vpk | 0805 ≈ 150 V | ✓ continuous; ✗ surge (AFE-02) |
| Cross current | 246 µA pk | TI example 100 µA | ✓ |
| AMC input filter | (2.2 k + 2.2 k + ~1 k) · 4.7 nF → ≈ 6.3 kHz | ≪ 20 MHz modulator | ✓ |

**Current channel (phase A):** CT_AP/CT_AN each go to GND through R77∥R80 and R78∥R79 (4.435 Ω each, 8.87 Ω total burden, midpoint at GND). Then R81/R82 1 k + C87/C88 22 nF to GND (≈ 7.2 kHz) → IAP/IAN. At ADE full scale (±0.5 V per pin) the CT secondary current is 0.5 / 4.435 = 113 mA pk ≈ **80 mA rms**. For example, a 2000:1 CT gives ≈ 160 A rms primary at full scale.

## Register

| ID | Severity | Status | Title |
|---|---|---|---|
| AFE-01 | **Blocker** | Open | No terminals for the mains voltage inputs (`AC_xP/xN`) or the CT inputs (`CT_xP/xN`); no fuse or MOV |
| AFE-02 | Major | Open | 220 k 0805 divider resistors: surge voltage and creepage rating |
| AFE-03 | Major | Open | DCDC_IN/LDO_OUT 100 nF missing; the 100 nF sits on DCDC_OUT instead |
| AFE-04 | Minor | Open | HLDO_OUT decoupling is 1 µF + 1 nF (TI: 100 nF + 1 nF) |
| AFE-05 | Minor | Open | DIAG outputs unused |
| AFE-06 | Minor | Open | CT open-secondary and ESD protection; CT ratio not documented |
| AFE-07 | Major | Open | Mains creepage and clearance on a 2-layer board (layout prerequisite) |
| AFE-08 | Info | Closed | Scaling verified (table above) |
| AFE-09 | Info | **Resolved** | HGND now referenced to the INN side of Rsns (design-notes item 1) |
| AFE-10 | Info | **Resolved** | HLDO_OUT label typo fixed (design-notes item 2) |

## Records

### AFE-01 · Blocker · Open — No input connectors
**Finding:** `AC_AP`, `AC_AN`, `AC_BP`, `AC_BN`, `AC_CP`, `AC_CN` each touch only one divider resistor (ERC `isolated_pin_label` on the root sheet). `CT_AP`…`CT_NN` touch only burden and filter resistors. No connector exists for the three phases, neutral, or the four CTs. Nothing in the input path limits a fault on the mains side either.
**Recommendation:**
- **Mains:** a terminal block rated for the installation category (e.g. 300 V CAT III, pitch ≥ 7.5 mm). Put a fuse or fusible resistor per phase and an MOV (e.g. 275 Vac) across each L–N before the divider. If neutral is shared, AC_AN/BN/CN can be one terminal.
- **CTs:** 4 × 2-pin connectors (or 3.5 mm jacks for SCT-013-style CTs).

**Decision:** —

### AFE-02 · Major · Open — Divider resistor rating
**Finding:** The six 220 k resistors per phase are 0805 (≈ 150 V working, ≈ 300 V overload). They are fine at 54 Vpk continuous. However, a 4 kV IEC 61000-4-5 surge splits to ≈ 670 V per resistor, and the pad gap of an 0805 gives < 1.5 mm creepage per element.
**Recommendation:** Use 1206 high-voltage or anti-surge parts (e.g. Vishay CRCW-HP/CRHV, Yageo RV/HV, ≥ 200 V working each), or MELF 0204. Keep the total string creepage ≥ the basic-insulation distance for 230/400 V. Use 0.1 %/25 ppm parts, or calibrate per phase, for metering accuracy.
**Decision:** —

### AFE-03 · Major · Open — AMC3330 low-side DC/DC decoupling
**Finding:** TI §7.4 asks for 100 nF from **DCDC_IN (pin 16, tied to LDO_OUT pin 13) to DCDC_GND (pin 15)**, placed close to the device. Nets `A/B/C_DCDC_IN` have no capacitor at all. C100/C105/C110 (100 nF) were added on `x_DCDC_OUT` (high side) instead. DCDC_OUT already has its required 1 µF + 1 nF (C98/C99 and equivalents).
**Recommendation:** Move C100, C105 and C110 to DCDC_IN–GND, or add three new 100 nF there and keep the extras.
**Decision:** —

### AFE-04 · Minor · Open — HLDO_OUT capacitors
**Finding:** C101/C106/C111 are 1 µF where TI shows 100 nF (C102/C107/C112 1 nF match).
**Recommendation:** Use 100 nF as in Figure 7-5 unless there is a reason for 1 µF, and record that reason.

### AFE-05 · Minor · Open — DIAG unused
**Finding:** U9/U11/U12 DIAG (pin 14) are not connected. DIAG is open-drain and goes low on high-side undervoltage or a missing supply.
**Recommendation:** Wire-OR the three to one GPIO with a 47 k pull-up to ESP_3V3. Firmware can then flag "voltage channel invalid" rather than report 0 V.

### AFE-06 · Minor · Open — CT input protection and documentation
**Finding:** The burden is on the board. If a CT is unplugged while the primary carries current, its secondary is open and can develop a high voltage. The CT model and ratio are not recorded anywhere in the design.
**Recommendation:** Record the CT part number and ratio, and the resulting full-scale primary current (FS secondary ≈ 80 mA rms). Either add a bidirectional TVS (e.g. SMAJ5.0CA class) across each CT connector, or specify voltage-output CTs with internal burden.

### AFE-07 · Major · Open — Isolation layout prerequisites
**Finding:** The AMC3330 is a 4250 Vrms reinforced part, but the barrier is only as good as the PCB. On a 2-layer board, mains copper, the HGND pours and the low-side ground must keep reinforced creepage/clearance (≈ 8 mm for 300 V CAT III, pollution degree 2).
**Recommendation:** Before layout, define a keep-out / milled slot under each AMC3330, keep mains traces off any layer under the low-voltage area, and put "MAINS" silk markings around the high-voltage area. See SYS-01 for the layer count.

### AFE-08 · Info · Closed — Scaling
Verified in the table above. The AMC3330 runs at 25 % of its input range so that the ADE9430 sits at half scale at nominal. Raising Rsns would clip the ADE input, so the trade-off is accepted.
**Decision:** 2026-10-26: keep 3 × 220 k per leg + 1 k Rsns (or equivalent HV parts per AFE-02).

### AFE-09 · Info · Resolved — HGND reference
**Decision:** 2026-10-26: verified in the netlist. `A/B/C_HGND` (pins 2, 8) connect to the INN side of R96/R112/R123 through R105/R114/R125 0 Ω. This closes item 1 of `AFE_AMC3330_to_ADE9430.pdf`.

### AFE-10 · Info · Resolved — HLDO_OUT label
**Decision:** 2026-10-26: verified. Pin 5 nets are `x_HLDO_OUT` and C101/C102 (and the B/C equivalents) connect. This closes item 2 of the design notes. (Item 3, the 100 nF on DCDC_IN, is still open as AFE-03; item 5, the PQM interface values, is open as PQM-01.)
