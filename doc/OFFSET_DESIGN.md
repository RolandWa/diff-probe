# Offset design for the OPA847 diff-probe (AutoProbe OFFSET = current source)

Date: 2026-12-18. Scope: choose the offset network (R9, R10, C13, C16 on the diff-probe board; R2, C1 on the AutoProbe interface board) **without any PCB change** (values / swaps / a part across an existing pad pair only).
Evidence labels: [V] verified (datasheet, patent, simulation in this folder), [O] observed in project files or on a web page, [?] unverified / assumption. **Everything below is simulation; nothing was measured on hardware.**
Final flat-bandwidth part set used throughout (call it **set L**, `D:\Ansys_proj\diff_probe_sim\lt_work\ltspice_robust_result.json`, `doc\BOM_OPA847_optimal_RC.csv`): R1 = R2 = 348 || 3.9 pF, R3 = 348 || 4.7 pF, R4 = 178 || 3.6 pF, R5 = 348, R6 = 604 || 1.6 pF, R7 = 95.3 || 1.0 pF, 0.15 pF pad capacitance on every place. Set 0 = as drawn (R1 = R2 = 100, R3..R6 = 1 k, R7 = 49.9).

## 1. Summary (read this first)

1. **The OFFSET pin is a current source (-1 ... +1 mA, tolerance +-0.01 mA, voltage limit +-6 V, compliance about +-5 V)**; the offset voltage is I x R_pin. 22 kOhm saturates at +-0.27 mA; the patent's 5 kOhm gives +-5 V at +-1 mA. Commercial single-ended probes turn this into +-8 ... +-20 V at the tip (1x ... 6x their dynamic range); the commercial **differential** probes N2818A / N2819A only have a trim of **+-95 mV / +-20 mV**. Details and sources: `Autoprobe\AUTOPROBE_INTERFACE_NOTES.md` section 2.2.
2. **Hypothesis confirmed [V, ngspice and LTspice agree to 0.01 %]:** R3 is also the gain resistor of stage 1, so the Thevenin impedance Zs of the offset node (about 1 kOhm as drawn) adds to R3 at low frequency and is shorted by C13 / C16 above about 160 kHz. With the network as drawn the DC gain of the true differential response is **11.3 % lower than the HF gain (set L) / 12.2 % lower (set 0)**; for the IN_N path alone 23 ... 25 % lower; the common-mode gain at DC rises from 0.039 to 0.265 (CMRR 27.5 -> 9.7 dB). The step sits between about 100 kHz and 1 MHz. The README's "0 dB at 2 MHz" reference hid it.
3. **Second finding, not asked for but it matters:** the flat-bandwidth optimisers (ngspice and LTspice) drive only the IN_P pad (IN_N grounded: `V1 pad_p pad_n AC 1`, `V2 pad_n GND` with no AC). R3, R4, C3, C4 (stage 1) are therefore **not constrained by their objective**, and the real differential response (V(pad_p) - V(pad_n)) and the IN_N-only response are **not flat** for set L (LTspice: true differential -3 dB 576 MHz with 2.9 dB peaking, IN_N path 10.7 dB peaking; ngspice 494 MHz with 16 dB). Also **a*b = 0.887** for set L, so the DC common-mode gain is 0.112 (CMRR 27.5 dB; with a*b = 1 it would be 65 ... 90 dB). The optimisers should be re-run with the true differential drive (and with the offset network in the circuit).
4. **The achievable offset is small and tied to R4:** the scope current enters the summing node of U1, whose feedback resistor is only R4 = 178 ohm. The input-referred offset per mA is at most **K_max = R4 b / (1 + b) = 113 mV/mA** (set L; 82 mV/mA for the ngspice set A), reached only if the whole 1 mA is injected. The "useful" range of 1x ... 2x the dynamic range (+-1.2 V ... +-2.2 V) is **not reachable without PCB changes** (it would need about 20 mA into the summing node).
5. **Trade-off (set L, AutoProbe R2 = 22 k):** +-20 mV at 0.05 % DC gain error; +-28 mV at 0.08 %; +-68 mV at 0.48 %; +-90 mV at 0.82 %; +-113 mV theoretical limit (table in section 6).
6. **Recommendation** (section 8): the network **R9 = 4.64 k, R10 = 75.0, R3 = 274 (was 348, C3 stays), C13 not fitted, C16 100 n, AutoProbe R2 = 22 k / C1 100 n unchanged -> +-20.0 mV, DC gain error -0.04 %, V(pin) +-3.9 V, offset path -3 dB at 205 Hz** (option 1, offset parts only), or better, together with a re-tune of stage 1 (R3 = 280, R4 = 196, C4 = 2.0 pF; R9 = 2.21 k, R10 = 60.4) that restores a*b = 1 (DC CMRR 70 dB) and gives a flat true-differential response in LTspice (-3 dB 410 MHz) (option 2). Emulate the **N2819A** EEPROM image (offset adjustment +-20 mV) so the displayed offset equals the real offset [?, see section 7].
7. Not verified: everything on hardware; the scope's real current-source behaviour; the EEPROM / attenuation handling in the scope; ngspice and LTspice disagree about the small-signal peaking of the OPA847 model (known, `D:\Ansys_proj\diff_probe_sim\README.md`), so all HF statements are LTspice-based unless both are given.

## 2. Offset current, pin voltage and commercial probes

Patent US 5,939,875 ("Offset Capability", `Autoprobe\US5939875.pdf`) [V]: the scope drives +-1 mA (+-0.01 mA) through pin 3 into a resistor R in the probe pod (preferred 5 kOhm, with a capacitor in parallel), compliance +-5 V, offset voltage limit +-6 V; zero current is calibrated with the pod disconnected (comparator + binary search); DAC resolution 0.015 uA. The scope selects the offset current from a table of probe characteristics (found by probe ID).

| R from pin 3 to probe common | V(pin) at +-1 mA | usable current |
|---|---|---|
| 5 kOhm (patent) | +-5 V | full range |
| 4.7 kOhm (as in the JLCPCB BOM of the interface board [O]) | +-4.7 V | full range |
| 22 kOhm (schematic of the interface board [O]) | +-6 V limit at +-0.27 mA | inner 27 % |
| 1 kOhm | +-1 V | full range, finer resolution |

Worked example, 1130A [V, Keysight product page]: dynamic range +-2.5 V, offset +-12 V at the tip: 1 mA x 5 kOhm = 5 V on the pin -> probe gain 12 / 5 = 2.4 (2.0 if the pin is limited at 6 V); offset / dynamic range = 4.8. Other probes: N2795A +-8 V / +-8 V (1x), N2796A / N2797A +-8 V / +-12 V (1.5x), 1152A +-5 V / +-20 V (4.0x, 1152A user guide), 1156A / 57A / 58A 5 Vpp / +-15 V (6x), **N2818A / N2819A (differential, 10:1): offset adjustment +-95 mV / +-20 mV** (datasheet 5990-4753, via testequity copy). Full table with sources in the notes file.

**EEPROM decode** (`D:\Ansys_proj\diff_probe_sim\eeprom_offset_floats.py`, report `eeprom_offset_floats_report.txt`; big-endian floats): the N2818A and N2819A dumps contain +-0.095 and +-0.02 = exactly the datasheet offset ranges; the N2795A dumps +-8 twice (dynamic and offset range); the 1156A / 1158A dumps 5.0 (dynamic range, Vpp), 100000 (100 kOhm), 10.0 (attenuation) and +-1.5 (+-15 V / 10 [?]); 0x40 = 0.0 and 0x44 = 0.5 (old layout) and 0x53 = 0.0 are the "default offset" of the EEVblog analysis (0 V for every dump) [?], the float at 0x57 (0.71 for 1156A, 0.704 for N2795A in two units, 0.171 for 1169A, 0 for 1158A.bin) is a type constant of unknown meaning [?]. The 1157A dump from the forum is a forum attachment and was not reachable; the GitHub repo `circuitvalley/Agilent_1152A_Smart_Probe_Patch` holds 1156A, 1158A (x2) and 1169A, which are already in `Autoprobe\memory\Agilent_1152A_Smart_Probe_Patch-main.zip`.

## 3. Circuit equations (U1 stage 1 on IN_N, U2 difference stage on IN_P)

With a = R4 / R3', b = R6 / R5, a*b = 1 the balanced case: Out(amp) = (1 + b) IN_P - b (1 + a) IN_N + a b V(oprec); a(f) = R4 / (R3 + Zs(f)) when Zs is the impedance of the offset node (R10 || C13 || (R9 + R2 || C1 || C16), scope source = open). At the scope: x R8 / (R7 + R8) = 50 / 145.3 = 0.344 (set L): IN_P path gain (1 + b) x 0.344 = 0.941 (-0.53 dB, the "gain at 2 MHz" of the optimiser), true differential gain ((1 + b) + b (1 + a)) / 2 x 0.344 = 0.922.

- DC differential gain error caused by Zs: -eps1 / (2 (1 + b)) with eps1 = relative drop of a (= 5.9 x smaller than eps1 for b = 1.7); DC common-mode gain 1 - b a_dc (instead of 1 - ab): the **common-mode / DC-CMRR error equals eps1**.
- Offset: the current I_inj entering the summing node shifts U1out by -R4 I_inj, the output by b R4 I_inj; input referred K = I_inj R4 b / (1 + b) per mA. With the pin network (Rp = AutoProbe R2, R9, R10, R3'): I_inj / I = [Rp / (Rp + R9 + Rn)] x [R10 / (R10 + R3')], Rn = R10 || R3'.
- **Why the range is small:** K <= R4 b / (1 + b) = 113 mV/mA however the resistors are chosen (set L), because the summing node cannot take more than the 1 mA of the source and R4 is only 178 ohm. All offset designs below are therefore trims.

## 4. Hypothesis test: DC gain vs HF gain with the network as drawn (both simulators)

`probe_offset_design.py verify`, differential-mode drive, gain at 1 Hz relative to 2 MHz [V]:

| Part set | offset network | DC vs 2 MHz gain, ngspice / LTspice | IN_N path alone | DC CMRR | common-mode gain at DC |
|---|---|---|---|---|---|
| set L | none (R3 = 348 to GND = reference) | 0.00 / 0.00 % | 0.0 % | 27.5 dB | 0.039 |
| set L | as drawn (99 k, 1 k, 1 n, 100 n; R2 = 22 k) | **-11.29 / -11.29 %** | -23.4 % | 9.7 dB | 0.265 |
| set 0 | as drawn | **-12.21 / -12.21 %** | -24.5 % | 10.9 dB | |
| set A | as drawn | -12.11 / -12.11 % | -24.9 % | 9.9 dB | |

Files: `offset_verify_L_run.txt`, `offset_verify_0_run.txt`, `offset_verify_A_run.txt`, plots `offset_verify_L.png` (`doc\offset_verify_L.png`). With the network as drawn the offset range is only **+-4.9 mV (set L, R2 = 22 k; +-4.4 mV with R2 = 4k7) or +-14 mV (set 0; +-13 mV)** because the 22 k / 99 k path clips at +-0.28 mA, i.e. the old network is a +-4 ... +-14 mV trim with an 11 ... 12 % gain error. The analytic model (low-frequency, ideal op-amps) predicts -12.0 % for set L (sim -11.3 %). The corner of the step is 1 / (2 pi R10 C13) = 159 kHz [calc].

## 5. Input dynamic range, common-mode range, useful offset range (set L)

DC sweeps (`probe_offset_design.py range --set L`, `offset_range_L_run.txt`, both simulators identical) with +-5 V supply, 50 ohm scope:

| Quantity | simulation (macromodel) | datasheet based |
|---|---|---|
| Differential input dynamic range (IN_P path, gain 0.941, 1 % compression) | +1.3 / -1.65 V | +-3.2 V (OPA847 swing into 100 ohm) / (1 + b) = **+-1.17 V** |
| Common-mode range (U1 output swing, 1 + a = 1.511) | +2.3 / -3.15 V | +-3.2 / 1.511 = **+-2.1 V**; CMIR +-3.1 V (min, 25 C) |
| Largest DC differential an IDEAL offset could cancel (IN_N = 0, IN_P = vd) | **2.2 V** (U1 output reaches 3.4 V; fails at 2.4 V) | needs V(oprec) = -6.8 V |

The macromodel swings +3.5 / -4.4 V, more than the datasheet guarantee (+-3.2 V min into 100 ohm, +-3.4 V typ [V, OPA847 datasheet]), so the datasheet numbers are used for the design. The README's "+-3.3 V" for the LMH6702 variant is the original three-amplifier design and does not apply here.

**Target range.** For commercial single-ended probes 1x ... 6x the dynamic range is typical; for this probe that would be **+-1.2 V ... +-2.2 V input referred** (upper limit: U1 swing for the IN_P-side DC, CMIR +-3.1 V for the other polarity). Since the current source can deliver at most K_max = 113 mV/mA, the **realistic target is a trim of +-20 mV ... +-70 mV**, the same class as the Keysight differential probes N2819A (+-20 mV) and N2818A (+-95 mV) [V datasheet]. A real +-1 V offset needs a PCB change (for instance a dedicated offset amplifier or a larger summing resistor outside the flat-bandwidth feedback network): **not done**.

What the scope displays: for an emulated N2819A it shows an offset range of +-20 mV (float 0.02 in the dump) [?]; for the 1158A dump used by the 1152A mod board it would believe +-15 V (15 V/mA), i.e. a displayed offset of 1 V would produce only 1.3 mV of real shift with the designs below.

## 6. Trade-off: offset range vs DC gain error (analytic scan, E96, set L)

`probe_offset_design.py tradeoff --set L` (`offset_tradeoff_L_run.txt`, `offset_tradeoff.csv`): for each limit of eps1 the E96 design with the largest K; C13 not fitted, C16 = AutoProbe C1 = 100 nF, HF resistance R3' + (R10 || R9) kept within 1 % of 348 ohm, |V(pin)| <= 4.5 V at 1 mA. AutoProbe R2 = 22 k:

| eps1 limit | diff gain error | R9 | R10 | R3' | K = range at +-1 mA | V(pin) at 1 mA | DC CMRR (error part) |
|---|---|---|---|---|---|---|---|
| 0.25 % | 0.04 % | 5.36 k | 76.8 | 274 | +-19.8 mV | 4.35 V | 61 dB |
| 0.5 % | 0.08 % | 5.49 k | 110 | 243 | +-28.1 mV | 4.44 V | 55 dB |
| 1 % | 0.16 % | 5.49 k | 158 | 196 | +-40.2 mV | 4.45 V | 49 dB |
| 2.9 % (limit for 0.5 % diff gain error) | 0.48 % | 5.49 k | 274 | 86.6 | **+-68.5 mV** | 4.44 V | 41 dB |
| 5 % | 0.82 % | 5.62 k | 374 | 0 (jumper) | +-90 mV | 4.48 V | 35 dB |
| 10 % | 1.6 % | 3.09 k | 392 | 0 | +-99 mV | 2.7 V | 29 dB |
| 30 % | 4.8 % | 1.15 k | 499 | 0 | +-107 mV | 1.1 V | 20 dB |
| ideal limit | - | - | - | - | +-113 mV | | |

(The "DC CMRR (error part)" is 20 log(G_dd / eps1-induced CM gain); the real DC CMRR of set L is further limited to 27.5 dB by a*b = 0.887, section 9.) Rp = inf (R2 not fitted) gives similar values (+-59 mV in the 2.9 % row for set A); **R2 = 4.7 k (as built, BOM) costs 25 %** of K (+-51 mV instead of +-68 mV in the 2.9 % row). Keeping the AC-grounded offset node (C13 as drawn, R3 = 348 unchanged) forces R10 below about 2 ohm for 0.5 %: design LK, K = 0.5 mV/mA = useless.

## 7. Candidate designs (set L, verified in ngspice and LTspice)

Design names refer to `probe_offset_design.py` (DESIGNS). AutoProbe R2 = 22 k, C1 = 100 n, diff-probe C16 = 100 n in all rows; C13 not fitted except LK. "Step" = DC gain relative to 2 MHz (true differential, both simulators agree). Offset values are simulated (both agree). HF columns: IN_P-only path = what the optimisers optimised, true differential = the real probe.

| Design | R3' | R9 | R10 | K = +-range | step | V(pin) at 1 mA | offset path -3 dB | IN_P path f3 / peak (ng; lt) | true differential f3 / peak (ng; lt) |
|---|---|---|---|---|---|---|---|---|---|
| as drawn | 348 | 99 k | 1 k + C13 1 n | +-4.9 mV (clips at 0.28 mA) | -11.29 % | 18 V -> clipped | 44 Hz | 540 MHz / 2.8 dB; 726 / 0.25 | 495 / 16.0 dB; 580 / 3.0 dB |
| LK (C13 kept) | 348 | 5.49 k | 2.0 + C13 100 n | +-0.53 mV | -0.08 % | 4.4 V | 181 Hz | 541 / 2.8; 726 / 0.25 | 494 / 16.1; 576 / 2.9 |
| **LA** (K = 20, N2819A) | 274 | 4.64 k | 75.0 | **+-20.4 mV** | **-0.04 %** | 3.9 V | 205 Hz | 542 / 2.1; 727 / 0.10 | 510 / 6.6; 313 / 0 |
| LD | 243 | 5.49 k | 110 | +-28.7 mV | -0.08 % | 4.4 V | 179 Hz | 542 / 2.2; 728 / 0.12 | 527 / 7.2; 265 / 0 |
| LB | 86.6 | 5.49 k | 274 | +-70 mV | -0.47 % | 4.4 V | 179 Hz | 546 / 2.4; 732 / 0.21 | 555 / 16.9; 197 / 0 |
| LC | 0 (jumper) | 5.62 k | 374 | +-93 mV | -0.81 % | 4.5 V | 177 Hz | 540 / 2.4; 733 / 0.23 | 556 / 15.1; 190 / 0.9 |
| **LR1a** (option 2, stage 1 re-tuned) | 280 (R4 196, C4 2.0 pF) | 2.21 k | 60.4 | **+-20.0 mV** | **-0.08 %** | 2.05 V | 387 Hz | 541 / 2.4; 725 / 0.25 | 466 / 10.7; 410 / 0 |

Reading: (a) the **IN_P path is unchanged** by every offset network (it does not pass through R3), so the optimisers' flat-bandwidth result is not disturbed; (b) the **DC gain step is removed** (-0.04 ... -0.08 % for the trim designs, -0.47 % for the +-70 mV design, -0.81 % for +-93 mV); (c) the **true differential and IN_N responses do change** because Zs is a resistor in series with R3 instead of an AC ground (C13) - the reference itself (set L, no network) is not flat there, and LTspice sees the changed designs without peaking but with a lower -3 dB point (190 ... 313 MHz vs 576 MHz with 2.9 dB peaking); ngspice sees 16 dB peaking for all. This is why stage 1 should be re-tuned together with the offset network (section 9).

### Recommended offset network (clear recommendation)

**Option 1 - offset parts only (keeps set L, K = +-20 mV):** diff-probe **R3 348 -> 274 ohm (C3 4.7 pF stays), R9 99 k -> 4.64 k, R10 1 k -> 75.0 ohm, C13 1 nF -> not fitted**, C16 100 nF unchanged; AutoProbe board R2 22 k and C1 100 nF unchanged. If the built interface board really carries R2 = 4k7 (PCB / BOM say so): R9 4.32 k, R10 121 ohm, R3 232 ohm give the same +-20.0 mV (analytic; diff gain error 0.08 %, V(pin) 2.3 V). R3 + (R10 || R9) = 274 + 73.8 = 347.8 ohm = the original 348.
**Option 2 - together with the stage-1 re-tune (needs the coordinator's decision, section 9):** R3 -> 280, R4 178 -> 196, C4 3.6 -> 2.0 pF, R9 -> 2.21 k, R10 -> 60.4, C13 not fitted; a*b = 1.001; K = +-20.0 mV, DC step -0.08 %, DC CMRR 70 dB, V(pin) +-2.05 V; LTspice true-differential -3 dB 410 MHz without peaking (IN_P path 725 MHz / 0.25 dB, IN_N path 640 MHz / 5.4 dB peaking); ngspice does not confirm the flat differential response (10.7 dB peaking).
Why +-20 mV and not +-68 mV: the priority was DC gain within 0.5 % **and** a matched displayed offset; +-68 mV (LB) is the wider option when the scope's displayed offset need not be exact (the real shift is then 3.4x the displayed value with the N2819A image and 0.72x with N2818A). A +-93 mV design (LC) misses the 0.5 % gain target (-0.81 %).

**EEPROM / scope view [?].** The scope does not measure the pin resistor; it takes the offset scaling from the probe type (patent: table of probe characteristics; Hacking-EEPROM page: only type string and serial read; EEVblog firmware analysis: two extra floats). Use the **N2819A image** (`Autoprobe\memory\N2819A.txt`: offset range float +-0.02 at 0x36 / 0x3A) with Option 1 or 2 (K = 20 mV/mA): displayed offset = real offset only if the scope maps full-scale +-1 mA to the type's offset range [?, assumption, needs a measurement of the pin current vs displayed offset]. N2818A (+-95 mV) cannot be matched within 0.5 % (needs K = 95 mV/mA, diff gain error 1.4 %). **Do not use the 1158A / 1156A / N2795A / N2796A images for this probe** (15 V/mA, 8 V/mA ...): the displayed offset would be off by a factor 400 ... 750. All emulated types are 10:1 attenuation probes (0.1 float in the N2818A / N2819A dumps, 10.0 in 1156A / 1158A) while the diff-probe has gain 1 into 50 ohm: whether the scope allows overriding the attenuation of a recognised smart probe is unknown [?]; open question.

**AutoProbe board R2 / C1:** leave **R2 = 22 k and C1 = 100 n** (22 k gives the highest K of the practical values; the +-0.27 mA clipping of the old network is gone because the new network keeps |V(pin)| below 4.5 V). The schematic says 22 k, the PCB / BOM say 4k7 [O] - check the built board and use the matching row of section 6 / this section.

## 8. Other criteria

- **HF loading (iii):** the offset parts are now resistive and permanent: R3' + (R10 || R9) = 348 ohm (Option 1) in the signal path. C13 is removed because an AC-grounded node would bring the old step back; the IN_P path is identical to the reference (above). Pin side: C16 + C1 = 200 nF AC-ground the pin, R9 (2.2 ... 5.5 k) isolates the u1m summing node from the cable.
- **Offset path speed (iii):** -3 dB 205 Hz (LA), 387 Hz (LR1a) vs 44 Hz as drawn; settling to 0.1 % about 5 ms (LA) / 2.5 ms (LR1a).
- **Noise (iv) [calc]:** the thermal noise of the network is the noise of the series resistance R3' + Re Zs = 348 ohm, unchanged by construction (as drawn the same 348 ohm of R3 appears at HF): about 0.81 nV/sqrt(Hz) at the scope output at 1 MHz (R3 branch, 0.34 nV of it from Zs = 59 ohm in LR1a, 0.34 / 0.64 nV for Zs = 74 / 261 ohm in LA / LB), comparable to the OPA847's own voltage noise (0.85 nV/sqrt(Hz) per amplifier at the input). The scope's current-source noise (not specified [?]) reaches the output with the transimpedance T = 19 Ohm (LA, LR1a at DC; 65 ohm for LB): 0.019 nV/sqrt(Hz) per pA/sqrt(Hz), filtered above 205 Hz / 387 Hz.
- **Resolution (v):** DAC step 0.015 uA (patent) x K 20 mV/mA = 0.3 uV; current tolerance +-0.01 mA = +-0.2 mV (LA) / +-0.7 mV (LB); zero calibrated to +-0.1 uA = +-2 uV. Absolute offset accuracy is dominated by resistor tolerances (K depends on R4, R5, R6, R3', R9, R10, R2; 1 % parts -> about +-2 ... 3 % [calc, ?]).
- **Drift / power (vi):** thin-film 0402 25 ... 100 ppm/K: 20 K rise changes K by <= 0.2 % and the DC gain error by a negligible amount; R9 dissipates (1 mA)^2 x 5.5 k = 5.5 mW (0402 rating 62.5 mW); R10, R3' carry micro-amps. Zero-offset output error unchanged (2.5 mV with all designs vs 2.6 mV without network [V sim]; the OPA847 bias current -19 uA typ).
- **Parts:** all E96 1 % 0402; no exotic values (2.21 k, 4.64 k, 5.49 k, 60.4, 75.0, 274, 280); 0 ohm only in design LC.
- **Footprints [V, `offset_pcb_check.py`]:** diff-probe R3, R9, R10, C13, C16 are two-pad `R_0402` / `C_0402` places on nets `/offset_prec`-`Net-(U1--)`, `/offset`-`/offset_prec`, `/offset_prec`-GND, `/offset_prec`-GND, `/offset`-GND (matches the netlist); AutoProbe R2 / C1 are 0402 hand-solder footprints on `Offset`-GND. No cuts or jumpers needed. Note: `diff-probe.kicad_pcb` still has R7 = 10 ohm and the PCB values are older than the schematic (value fields only).

## 9. Stage-1 re-tune and the true differential response (extra finding)

`probe_offset_stage1_retune.py` (LTspice, 686 candidates of R3', R4 (E96), C3, C4 (coarse C0G grid) with the network D1 (R9 5.49 k, R10 110, Zs 108 ohm) and a*b = 1 +-1 %; three probe copies per run: true differential, IN_P only, IN_N only): the best candidates give a **flat true-differential response (no peaking) with -3 dB 330 ... 460 MHz**, IN_P path 726 MHz, IN_N path 650 ... 670 MHz with 2.5 ... 5.7 dB peaking, e.g. R3' 232 / R4 196 / C3 4.7 / C4 2.0 (369 MHz, IN_N peak 3.5 dB) or R3' 178 / R4 165 / C3 3.3 / C4 2.0 (462 MHz, IN_N peak 5.7 dB). `retune_D1_run.txt`, `stage1_retune_D1.json`. Verified with the exact network values in `probe_offset_design.py verify` (designs LR1n = sets LR1, LR1a, LR2n): LR1a (network matched to K = 20 mV/mA) gives the row in section 7. The search is coarse (one design, no Monte Carlo over tolerances / pad capacitance, LTspice only; ngspice disagrees about the peaking) - treat it as an indication that stage 1 must be re-optimised with the true differential drive, not as a final part set.

## 10. Caveats, unverified items, open questions

- All results are simulations of the TI OPA847 macromodel with ideal passives (+0.15 pF pad capacitance for set L); **no measurement**. ngspice-46 and LTspice 26 disagree about the small-signal peaking of the model (documented in the sim README); DC / low-frequency / offset numbers agree to 0.01 %.
- The scope pin 3 is modelled as an ideal current source (infinite impedance, no capacitance, no noise); the real output impedance, compliance, capacitance and noise are unknown [?]. The probe pod is calibrated for zero current with the pod disconnected (patent), so an open pin is safe.
- The mapping "scope offset setting -> pin current" (assumed: full-scale offset range of the emulated type = +-1 mA) is [?]. Which EEPROM image is programmed in the interface board is not recorded [?]. Attenuation handling for 10:1 types vs gain 1 of the probe [?].
- R2 of the interface board: 22 k (schematic) vs 4k7 (PCB / BOM) [O]. **User answer 2026-12-18:** the built board probably carries 22 k (not checked; can be changed) -> measure R2 with a multimeter (pin 3 to GND, board unplugged) before soldering the diff-probe values; use the 22 k row if 22 k, the 4k7 row otherwise.
- **User answers 2026-12-18:** no EEPROM is programmed on the interface board yet -> program the N2819A image (`Autoprobe\memory\N2819A.txt`) first; whether the scope lets a recognised smart probe override the 10:1 attenuation is unknown (user: probably yes, not sure) [?] -> test with the first programmed board (set the displayed attenuation to 1:1 in the scope channel menu and check the gain with a known signal).
- The 1157A EEPROM dump was not obtainable (forum attachment).
- Offset ranges of 1130A (+-12 V single-ended), 1152A, N2795A / 96A / 97A, 1156A ... 58A and N2818A / N2819A are datasheet values; the 1152A dynamic range / offset (+-5 V / +-20 V) comes from the user guide text on manualzz [O].

## 11. Files

- `D:\Ansys_proj\diff_probe_sim\probe_offset_design.py` (analytic trade-off, ngspice + LTspice verification, range sweeps, K matching), `probe_offset_stage1_retune.py`, `eeprom_offset_floats.py`, `offset_pcb_check.py`; results: `offset_verify_*.json|png|_run.txt`, `offset_tradeoff*.csv|_run.txt`, `offset_range_*_run.txt`, `retune_D1_run.txt`, `stage1_retune_D1.json`, `eeprom_offset_floats_report.txt`. Copies in `D:\Ansys_proj\KnowledgeBase_sim_tools\scripts\library\spice\diff_probe_opa847_bw\`.
- New netlist `simulation\ltspice\diff_probe_opa847_offset.cir` (designs 0 / LA / LR1a, true differential drive).
- `doc\BOM_OFFSET_NETWORK.csv`, `doc\offset_verify_L.png`.

## 12. Sources

US 5,939,875 (`Autoprobe\US5939875.pdf`); EEVblog "Agilent probe interface (AutoProbe and Probe Id)" (`Autoprobe\Agilent probe interface ... Page 1.pdf`); electronicprojectsforfun "Hacking Keysight Autoprobe EEPROMs" (`Autoprobe\Hacking Keysight Autoprobe EEPROMs - Electronic Projects for Fun.pdf`); Keysight N2795A/96A/97A data sheet 5990-6480; Keysight 1130A product page (dynamic +-2.5 V, offset +-12 V); 1152A user guide 9018-40052 (`keysight.com/us/en/assets/9018-40052/user-manuals/9018-40052.pdf`, text via manualzz); Keysight 1156A/1157A/1158A (1158A product page: +-15 V offset, 5 Vpp); Keysight N2818A / N2819A data sheet 5990-4753 (`assets.testequity.com/te1/Documents/pdf/N2818A-N2819A-ds.pdf`: offset adjustment -95 ... +95 mV / -20 ... +20 mV); TI OPA847 data sheet (`doc\OPA847.pdf`: swing +-3.4 V typ / +-3.2 V min into 100 ohm, CMIR +-3.3 V typ / +-3.1 V min, bias -19 uA typ, en 0.85 nV/sqrt(Hz)); `Autoprobe\memory\*` EEPROM dumps and `Agilent_1152A_Smart_Probe_Patch-main.zip` (circuitvalley).
