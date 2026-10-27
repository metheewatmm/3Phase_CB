# 01 — PoE input and isolated flyback (`POE-xx`)

- **Sheets:** `PoE_Powertree` → `RJ45&RECT.kicad_sch` (20 parts), `Flyback.kicad_sch` (65 parts)
- **Function:** 802.3at PD (Class 4) on the shared data/PoE RJ45 → TPS23731 hotswap and PSR flyback → isolated ~5 V `VOUT` → Power sheet ORing → `+5V`
- **Sources:** TPS23731 datasheet (`Resources/tps23731.pdf`), TPS23731EVM-095 user guide, TI PoE PD guideline, LPJG0926HENL drawing (`Resources/C22457393.pdf`)
- **History:** Records POE-01…POE-16 continue findings F1…F16 from [`../PoE_Powertree_review_trace.md`](../PoE_Powertree_review_trace.md) (2026-10-21), so the numbers match (F1 = POE-01, and so on). Each was re-checked against the 2026-10-26 netlist. The pin-by-pin TPS23731 table and the power-path trace are still in that file.

## Register

| ID | Severity | Status | Title |
|---|---|---|---|
| POE-01 | Blocker | Open | C71 33 µF and C82 220 µF polarized bulk caps use `C_0603` |
| POE-02 | Blocker | Open | Parts with no footprint: C84, C85, R73, D23, J3, J4 (R71 is now DNP) |
| POE-03 | Blocker | Open | PCB not updated from schematic (see SYS-02) |
| POE-04 | Major | Partially resolved | R71 1 MΩ across the isolation barrier; R73 Earth↔GND |
| POE-05 | Major | Open | C71 bulk cap rated 63 V on a 57 V rail clamped at ~93 V |
| POE-06 | Major | Verify | RCD clamp (R64/C67/D17) vs T1 leakage; Q6 is a 150 V part |
| POE-07 | Minor | Open | J3 (DTHR) / J4 (EMPS) jumpers leave undefined states when open |
| POE-08 | Minor | Open | Generic global labels (`VDD`, `VSS`, `VCC`, …) on the 57 V domain (see SYS-03) |
| POE-09 | Major | Open | Output budget ≈ 22 W / 4.4 A; current-limit margin thin at low line |
| POE-10 | Minor | Open | J5/J7 1.00 mm headers (≈1 A) on `VOUT` |
| POE-11 | Minor | Open | R40/R41 use `LED_0603` footprint |
| POE-12 | Minor | Open | D23 status LED ≈0.3 mA (dim) |
| POE-13 | Minor | Open | Missing PWR_FLAGs (ERC `power_pin_not_driven`) |
| POE-14 | Minor | Open | Optional second SMAJ58A RTN→VSS (TI §9.2.1.1.2) |
| POE-15 | Info | Open | L6 CDRH3D28 uses the CDRH3D23 footprint (3D height only) |
| POE-16 | — | Moved | PHY-side center-tap cap: now tracked as ETH-04 |
| POE-17 | Minor | Open | T2P / "PoE present" status does not reach the ESP32-P4 |

## Records

### POE-01 · Blocker · Open — Bulk caps on 0603 footprints
**Finding:** C71 `33uF 63V` (VDD→GND2) and C82 `220uF 25V` (VOUT→GND) are `Device:C_Polarized` on `Capacitor_SMD:C_0603_1608Metric`. Neither value exists in 0603, and polarized parts need a polarized footprint.
**Recommendation:** Pick real parts, e.g. an electrolytic or polymer can (`CAP-SMD_BD8.0-L8.3-W8.3` already exists in `p4_devkit.pretty`) or a 1210/1812 MLCC bank. C71 must also be ≥100 V (POE-05).
**Decision:** —

### POE-02 · Blocker · Open — Missing footprints
**Finding:** C84 (2.2 nF/2 kV, GND2↔GND), C85 (2.2 nF/2 kV, Earth↔GND), R73 (1 M, Earth↔GND), D23 (LED), J3, J4 have no footprint. R71 is DNP but still has none.
**Recommendation:** C84/C85: 1808/1812 Y-rated safety caps (Y2 or 2 kV class). R73: see POE-04. J3/J4: see POE-07. D23: LED_0603.
**Decision:** —

### POE-03 · Blocker · Open — PCB out of sync
Tracked as SYS-02.

### POE-04 · Major · Partially resolved — Resistors across isolation
**Finding:** R71 1 MΩ GND2↔GND bridged the 1500 Vrms barrier. **R71 is now DNP**, which resolves the GND2↔GND part. R73 1 MΩ (Earth↔GND) is still populated, with no footprint.
**Recommendation:** Remove R71 from the schematic, or keep it DNP with no footprint, so nobody assembles it by accident. For R73, use a high-voltage part (e.g. a 1206 HV/MELF rated ≥ 1 kV) or two in series, if chassis Earth will be hipot-tested.
**Decision:** 2026-10-26: R71 set to DNP (observed in the schematic; reason not recorded). Close after R73 is decided.

### POE-05 · Major · Open — C71 voltage rating
**Finding:** C71 is 63 V. Hotswap ON puts full VDD on it, and D19 SMAJ58A clamps at ~93 V during surge. All the other primary caps (C67–C70, C72) are 100 V.
**Recommendation:** Use a 100 V part.
**Decision:** —

### POE-06 · Major · Verify — RCD clamp margin
**Finding:** R64 39 k ∥ C67 0.1 µF with D17 ES1D. Vr ≈ 5.33 × 5.45 V ≈ 29 V. Ipk ≈ 2.2 A at 22 W out. With only ~0.5 µH of leakage, the clamp settles near 120 V, so the drain sees 57 + 120 ≈ 180 V, above Q6 FDMS86252L's 150 V.
**Recommendation:** Get L_lk from the Würth 749119550 datasheet and recompute P_clamp = ½·L_lk·Ipk²·f·Vc/(Vc−Vr). Lower R64, or use a TVS/Zener clamp. On bring-up, scope the drain at 57 V and full load.
**Decision:** —

### POE-07 · Minor · Open — DTHR/EMPS jumpers
**Finding:** With J3 open, DTHR has only C60 (no R to FRS and no tie to VB), which is undefined in the datasheet. J4 open means auto-MPS on. Both jumpers have no footprint.
**Recommendation:** Hard-wire R49 237 k DTHR→FRS for dithering (TI value with 2.2 nF), or tie DTHR to VB. Decide EMPS and replace J4 with a solder jumper or a fixed connection.
**Decision:** —

### POE-08 · Minor · Open — Generic global labels on 57 V domain
Tracked as SYS-03.

### POE-09 · Major · Open — Output power budget
**Finding:** Class 4 gives 25.5 W at the PD × ~88 % ≈ 22 W ≈ **4.4 A at 5 V**. The current limit is V_CS(min) 0.227 V / R59 82 mΩ = 2.77 A, minus slope compensation ≈ 2.3 A, against ~2.2 A primary at 22 W / 40 V. That is thin at low line.
**Recommendation:** Write down the worst-case 5 V load. Logic is ≈ 0.6–0.7 A on 3.3 V ≈ 0.5 A at 5 V (see PWR-07), plus the **actuator** peak. If the actuator can pull more than ~3 A, drop R59 to 68–75 mΩ or limit the actuator inrush.
**Decision:** —

### POE-10 · Minor · Open — J5/J7 headers
1.00 mm-pitch headers on `VOUT` are rated ≈1 A. They are fine as test points, but not for the actuator supply.

### POE-11 · Minor · Open — R40/R41 footprint
These are resistors on `LED_SMD:LED_0603_1608Metric`. Switch to `R_0603` for a clean BOM and CPL.

### POE-12 · Minor · Open — D23 brightness
5 V through R74 10 k gives ≈0.3 mA. Use 2.2–3.3 k if the LED should be visible.

### POE-13 · Minor · Open — PWR_FLAGs
ERC reports `power_pin_not_driven` at #PWR068 (RJ45&RECT) and #PWR097 (Flyback). Add PWR_FLAGs on VDD, VSS/GND2, VCC, VREG, VOUT and Earth.

### POE-14 · Minor · Open — Optional RTN→VSS TVS
TI suggests a second SMAJ58A (K at RTN, A at VSS) for ESD between input and output. It is cheap; consider it.

### POE-15 · Info · Open — L6 3D model
L6 is the CDRH3D28NP but uses the CDRH3D23NP footprint. The pads are identical; only the 3D height is wrong.

### POE-17 · Minor · Open — PoE status not visible to firmware
**Finding:** T2P drives U10 FOD817. Its output goes only to D23 through J7. The ESP32-P4 can't tell whether it is running from PoE, or whether the PSE granted Type-2 power.
**Recommendation:** Route the U10 collector (with a pull-up to ESP_3V3) to a free GPIO, and keep the LED optional. Firmware can then refuse to fire the actuator when running from USB power only (see PWR-05).
**Decision:** —

## Verified OK (2026-10-26)

- Bridge D4–D16 polarity: pin 1 = K on the `+` node (via R45/L3 → VDD), anodes on PRxx; D5/D12/D14/D16 to the `−` node.
- The magjack is rated for **802.3at**, 720 mA/pair at 57 V, 1500 Vrms hipot. The Class 4 input current is ≈0.6 A at 42 V, so this is OK.
- Isolation partition: only T1, U10, C84 (and R71, now DNP) cross GND2↔GND.
- TPS23731 pin configuration: see the pin table in the 2026-10-21 trace. No connectivity changes since then.
