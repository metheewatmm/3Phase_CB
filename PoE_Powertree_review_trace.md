# PoE_Powertree — Review Trace

- **Scope:** `PoE_Powertree.kicad_sch` → sub-sheets `RJ45&RECT.kicad_sch` (20 parts) and `Flyback.kicad_sch` (65 parts)
- **Date:** 2026-10-21 · KiCad 9.0.7 · schematic-only review
- **Basis:** kicad-happy `analyze_schematic.py` output, raw-file net tracing, and the TPS23731 datasheet (TI SLVSER7, Table 6-1 pin functions, §8–9 design procedure). Other parts were checked against their LCSC/KiCad symbols and footprints only (consistency, not datasheet-verified).
- **Verdict:** The topology is right and the TPS23731 configuration matches TI's reference values. The schematic is **not ready for layout sync**: 2 footprint blockers, 7 parts with no footprint, and the PCB has not been updated from this schematic yet.

---

## 1. Power path trace

Diagram: [`PoE_Powertree_power_path.html`](PoE_Powertree_power_path.html). Open it in a browser. It shows the primary and secondary zones, the isolation barrier, the bias/PSR loop and the T2P status path; the two focal blocks are U5 and the flyback primary (clamp risk, F6).

| Stage | Parts | Nets in → out | Notes |
|---|---|---|---|
| RJ45 magjack | RJ1 LPJG0926HENL | VC1–VC4 → PR12/PR36/PR45/PR78 | Line-side center taps carry PoE; PHY CTs (pins 4/5) → C33 22 nF |
| Schottky bridge | D4/D6/D13/D15 (K → +), D5/D12/D14/D16 (A → −), B2100 100 V/2 A | PRxx → VDD / VSS | R45/R46 0 Ω + L3/L4 742792641 (2 A); C58, C59 1 nF/100 V |
| PD interface | U5 TPS23731, D19 SMAJ58A, C72 0.1 µF | VDD/VSS → GND2 (RTN) | R55 25.5k DEN, R52 31.6 Ω CLS (Class 4), R51 49.9k REF; LINEUV 110k/10k → 35 V trip |
| Bulk + input filter | C71 33 µF, C70 0.1 µF, L6 3.3 µH, C68/C69 2.2 µF/100 V | VDD → node __111 | C71 rating/footprint issues: F1, F5 |
| Flyback primary | Q6 FDMS86252L 150 V, R59 82 mΩ, R57/D18 gate | __111 → T1 pin 1, drain → T1 pin 3 | RCD clamp D17 ES1D + R64 39k ∥ C67 0.1 µF (F6); 248 kHz (R50 60.4k) |
| Transformer | T1 Würth 749119550, 48 µH, 5.33:1:1:2 | Pri 1–3 · Aux 4–5 · Sec 9–6, 10–7 | Dots 1/4/9/10; flyback phasing correct |
| Bias / PSR loop | R67 3.9 Ω, C74 3.3 µF, R68 3.3k, D20 → VCC (C73 1 µF), FB divider R60/R61/R62 | T1.4 → CP; T1.5 → VREG → VCC, FB | VREG = 1.75 × (24.9+4.75)/4.75 ≈ 10.9 V |
| Output rectifier | D21 FSV1060V 60 V/10 A, snubber R69∥R70 20 Ω + C75 1 nF | T1 6/7 → VOUT | COUT 6× 22 µF + C82 220 µF (F1) + C83 1 µF |
| 5 V output | VOUT ≈ 10.9/2 − Vf ≈ 5.0 V | → Power sheet (Q9, Q8, C86), J5 | Budget ≈ 22 W ≈ 4.4 A (F9) |
| Isolation | C84 2.2 nF/2 kV + R71 1M (GND2 ↔ GND); C85 + R73 (Earth ↔ GND) | — | R71 needs HV rating (F4) |
| T2P status | VCC → R72 10k → U10 FOD817 → T2P; U10 C → R74 10k → D23 → J7 → VOUT | — | ≈0.9 mA LED drive, ≈0.3 mA indicator (F12) |

## 2. TPS23731 pin-by-pin check (from datasheet Table 6-1)

| Pin | Name | Net / part | Datasheet requirement | Status |
|---|---|---|---|---|
| 1 | CS | R58 1k → R59 82 mΩ | to current-sense resistor | ✅ |
| 2, 45, 46 | AGND, GND, PAD_G | GND2 | tie to RTN | ✅ |
| 3 | DTHR | C60 2.2 nF + J3 (VB / R49 237k→FRS) | C to RTN + R to FRS, or short to VB | ⚠️ see F7 |
| 4 | FRS | R50 60.4k → GND2 | 15000/f → 248 kHz | ✅ |
| 5 | APD | GND2 | to RTN if unused | ✅ |
| 7–9 | RTN | GND2 | — | ✅ |
| 11 | EMPS | J4 → GND2 | open = auto-MPS on, RTN = off | ⚠️ see F7 |
| 14 | T2P | U10 cathode | open-drain, ~1 mA | ✅ (≈0.9 mA) |
| 17 | REF | R51 49.9k → VSS | 49.9k 1 % | ✅ |
| 21 | CLS | R52 31.6 Ω → VSS | 32 Ω = Class 4 | ✅ |
| 23 | VDD | VDD, 0.1 µF + TVS to VSS | 0.1 µF + TVS | ✅ |
| 24 | DEN | R55 25.5k → VDD | 25.5k | ✅ |
| 27, 28, 47 | VSS, PAD_S | VSS | — | ✅ |
| 30 | TEST | NC | leave open | ✅ |
| 32 | I_STP | R56 499k → GND2 | R to AGND | ✅ |
| 33 | SST | C64 47 nF | to RTN | ✅ |
| 34/35 | FB/COMP | divider from VREG + RC network | PSR divider + comp | ✅ |
| 36 | EA_DIS | R54 0 Ω → GND2 | AGND for PSR | ✅ |
| 37 | VB | C62 100 nF | 0.1 µF | ✅ |
| 38 | LINEUV | 110k/10k from VDD | bulk monitor | ✅ (35 V trip) |
| 39 | PSRS | GND2 | AGND with diode rectifier | ✅ |
| 40 | VBG | C63 100 nF | 0.1 µF | ✅ |
| 42 | VCC | C73 1 µF/25 V, fed by D20 | ≥1 µF 25 V | ✅ |
| 43 | GATE | R57/D18 → Q6 | — | ✅ |
| 44 | CP | T1 pin 4 | lower end of bias winding | ✅ |

The symbol's pin numbering matches the datasheet, and the footprint `VQFN-45…RMT0045A` has 47 pads (45 pins plus 2 exposed pads), which is consistent.

## 3. Findings

### Blockers (fix before PCB update)

**F1 — C71 33 µF/63 V and C82 220 µF/25 V use `C_0603` footprints.**
These are polarized bulk caps; neither value exists in 0603. They will not fit, and they are polarized parts on a non-polarized pad. Pick real parts (e.g. 8×10 mm electrolytic, or a 1210/1812 MLCC bank) and assign the matching footprint. `CAP-SMD_BD8.0-L8.3-W8.3` already exists in `p4_devkit.pretty`.

**F2 — Seven parts have no footprint: C84, C85, R71, R73, D23, J3, J4.**
C84/C85 must be 2 kV-rated (typically 1808/1812 safety caps). R71/R73 cross high-voltage boundaries (see F4). J3/J4 are jumpers (see F7).

**F3 — The PCB has not been updated from the schematic.**
74 of the 85 PoE parts are missing from `BreakerPCB.kicad_pcb`, and refs like `U5`, `D4`, `J5` there are older, unrelated parts. KiCad matches by UUID, so run *Update PCB from Schematic* with "re-link footprints by reference" **off**. Re-check annotation afterwards.

### Should fix

**F4 — R71 1 MΩ bridges the isolation barrier (GND2 ↔ GND).**
During a 1500 Vrms / 2250 Vdc isolation test it carries ~2 mA and sees the full test voltage. A standard 0603/1206 resistor is rated only ~75–200 V. Either remove it (TI's reference design has only the 2 kV cap), or use a high-voltage-rated resistor or a series string with enough creepage. The same applies to R73 (Earth ↔ GND) if chassis Earth is ever hipot-tested.

**F5 — C71 bulk cap is rated 63 V.**
It sits VDD→RTN, so with the hotswap on it sees the full input. SMAJ58A clamps at ~93 V during a surge. Use a 100 V part, as all the other primary-side caps (C67–C70, C72) already are.

**F6 — Check the RCD clamp (R64 39k / C67 / D17) against the transformer leakage inductance.**
Clamp power is ≈ ½·L_lk·Ipk²·f·Vc/(Vc−Vr), with Vr ≈ 5.33 × 5.45 V ≈ 29 V and Ipk ≈ 2.2 A at 22 W out.
- With 39k, a leakage of only ~0.5 µH already puts the clamp near 120 V. Drain = 57 V + Vc ≈ 180 V, which exceeds Q6's 150 V rating.
- Get L_lk from the Würth 749119550 datasheet and recompute.
- A lower R (or a TVS/Zener clamp) may be needed, and R64 needs enough power rating (0.25 W 1206 now).
- On bring-up, measure the drain voltage at max load and 57 V.

**F7 — Jumpers J3 (DTHR) and J4 (EMPS) leave datasheet-undefined states when open.**
DTHR must either go to VB or have R_DTR to FRS. With J3 open, it has only C60. If dithering is wanted, hard-wire R49 from DTHR to FRS: 2.2 nF / 237k is exactly TI's value. Decide EMPS too (open = auto-MPS on) and drop J4, or give both jumpers real footprints (solder jumpers are cheapest).

**F8 — Global labels `VDD`, `VSS`, `VCC`, `VB`, `CP`, `CS`, `SS`, `UV`, `VREG`, `VOUT` are generic names for the 57 V domain.**
They don't collide with anything today (verified: no pins on other sheets). However, any future `VDD` global label, e.g. on an ESP32 or PHY sheet, would silently short logic to 57 V. Rename them to `POE_VDD`, `POE_VSS`, `FLY_VCC`, … or use hierarchical labels through `PoE_Powertree`.

**F9 — The output power budget is set by Class 4, not by the transformer.**
25.5 W at the PD × ~88 % ≈ 22 W out ≈ **4.4 A at 5 V**. Also check the current-limit margin: V_CSmax(min) 0.227 V / 82 mΩ = 2.77 A, minus slope compensation ≈ 2.3 A effective, against the ~2.2 A needed at 22 W / 40 V. That margin is thin at low line. Confirm the board's worst-case 5 V load (ESP32-P4 + PHY + AFE) is well under 4 A, or drop R59 to 68–75 mΩ.

### Minor / info

- **F10:** J5 (VOUT/GND output) and J7 use 1.00 mm-pitch headers, rated ≈1 A. That's fine for a test point but not for carrying the 5 V rail.
- **F11:** R40/R41 (RJ45 LED resistors) use the `LED_0603` footprint. It works, but switch to `R_0603` for a clean BOM/CPL.
- **F12:** The D23 status LED gets ≈0.3 mA (5 V through 10k), so it will be dim. Use 2.2–3.3k if you want it visible. The analyzer's LR-001 "no current-limit resistor" is a **false positive**: R74 is in series via U10.
- **F13:** Add PWR_FLAGs on VDD, VCC, VREG, VOUT and Earth. They are sourced by the bridge/transformer, which ERC can't see (analyzer RS-001 ×5).
- **F14:** TI suggests a second SMAJ58A from RTN (K) to VSS (A) for ESD between input and output (datasheet §9.2.1.1.2). Optional, but cheap.
- **F15:** L6 is CDRH3D28NP-3R3 but uses the `CDRH3D23NP` footprint. The pads are the same 3.8 × 3.8 mm; only the 3D model height is wrong.
- **F16:** Magjack PHY-side center taps (RJ1 pins 4/5) go to C33 22 nF → GND. That's correct for a voltage-mode PHY. Confirm against the IP101GRI reference schematic (the ETHERNET sheet's concern).

### Verified OK

- Bridge polarity: the B2100 footprint's cathode band is on pad 1, and the pin-1=K convention matches ES1D/SMAJ58A in the same library.
- Transformer dot convention: the primary dot on pin 1 (Vin), the secondary dots on 9/10 (GND) and the aux dot on 4 (CP) give correct flyback phasing. D21's anode is on the winding and its cathode on VOUT.
- Q6 gate: the D18 anode at the gate gives fast turn-off; the Power56 footprint matches FDMS86252L.
- Isolation partition: VDD/VSS/GND2 parts stay primary and GND/VOUT parts stay secondary. U10 and T1 are the only crossings besides C84/R71.
- Ferrite beads L3/L4 742792641 are rated 2 A / 150 mΩ against ≤0.75 A input current.

## 4. Not performed / limits

- PCB, cross-domain, EMC, thermal and Gerber analysis were not run, because the PCB doesn't contain these parts yet (F3).
- No SPICE simulation; no simulator was checked or used for this scoped review.
- Only the TPS23731 was checked against its datasheet. T1 (Würth 749119550), FDMS86252L, FSV1060V, FOD817D and LPJG0926HENL were checked against their library symbols and footprints only. MPNs are missing on all passives (analyzer SS-001).
- Output voltage (~5 V) is estimated from the turns ratio in T1's symbol description (5.33:1:1:2) and the FB divider. Confirm on bring-up.
