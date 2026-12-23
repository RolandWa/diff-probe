# Offset design for the diff-probe (AutoProbe OFFSET = current source): Variant A (OPA847) and Variant B (LMH6702)

Date: 2026-12-18 (Part II) / 2026-12-23 (Part I). Scope: choose the offset network (R9, R10, C13, C16 on the diff-probe board; R2, C1 on the AutoProbe interface board) **without any PCB change** (values / swaps / a part across an existing pad pair only; Variant B additionally swaps both ICs in the same footprint).
Evidence labels: [V] verified (datasheet, patent, simulation in this folder), [O] observed in project files or on a web page, [?] unverified / assumption. **Everything below is simulation; nothing was measured on hardware.**
(History, Part II) The first flat-bandwidth part set used in sections 1 ... 9 (call it **set L**, `D:\Ansys_proj\diff_probe_sim\lt_work\ltspice_robust_result.json`, list `BOM_OPA847_optimal_RC.csv`, now archived in `D:\Ansys_proj\_ARCHIVE\2026-12-23_superseded_by_variant_boms\`): R1 = R2 = 348 || 3.9 pF, R3 = 348 || 4.7 pF, R4 = 178 || 3.6 pF, R5 = 348, R6 = 604 || 1.6 pF, R7 = 95.3 || 1.0 pF, 0.15 pF pad capacitance on every place. Set 0 = as drawn (R1 = R2 = 100, R3..R6 = 1 k, R7 = 49.9).

# PART I - CURRENT DESIGN (2026-12-23): two variants, each with a JOINT optimisation of the signal path AND the offset network

Status: **both variants are kept as full deliverables** (user decision 2026-12-18 / coordinator). Variant A = 2 x OPA847 (the part on the board), Variant B = 2 x LMH6702 (SOT-23-5 on the SOT-23-6 footprint). Everything is simulation (LTspice 26, ngspice-46, 0.15 pF pad capacitance on every resistor place [?], TI OPA847 macromodel, National / TI LMH6702 macromodel = typical-curve models); **nothing is measured**. Evidence labels as above: [V] simulated / datasheet, [O] observed in project files, [?] unverified.
Part II (sections 1 ... 12 below) is the earlier single-ended OPA847 study and is kept as history: its part sets (R3 = 348 ..., "set L") were optimised with the signal on IN_P only and are NOT valid for the true differential drive; only its offset theory (sections 2, 3, 4) and the user answers in section 10 remain current.
Lists: `doc\BOM_VARIANT_A_OPA847.csv`, `doc\BOM_VARIANT_B_LMH6702.csv` (all changed elements of both boards; the superseded `BOM_OPA847_optimal_RC.csv`, `BOM_LMH6702_swap.csv`, `BOM_OFFSET_NETWORK.csv` are archived in `D:\Ansys_proj\_ARCHIVE\2026-12-23_superseded_by_variant_boms\`). Netlists: `simulation\ltspice\diff_probe_variantA_opa847.cir`, `diff_probe_variantB_lmh6702.cir` (AC, step, offset sweep; parameter `design` selects the AutoProbe-board row).

## A0. Method (both variants)

- Script `D:\Ansys_proj\diff_probe_sim\probe_joint_opt.py` (documented header): differential evolution over 12 continuous variables (R1 = R2, C1 = C2, R3', C3, a, C4, R5, C6, R7, C7, R9, R10; C13 NOT fitted, C16 = AutoProbe C1 = 100 nF, AutoProbe R2 fixed per run), R6 = R5 / a (balanced), **R4 = a (R3' + Zs) with Zs = R10 || R9 in series with R3'** so that a*b = 1. One LTspice run per generation (`.step param k` + `table()` lookups). Every candidate is evaluated at nominal and at two tolerance corners (R +-1 %, C +-0.1 pF), the worst of the three enters the objective.
- Objective: maximise the -3 dB frequency of the TRUE differential response (pad_p +0.5 V, pad_n -0.5 V, 0.1 V common mode, matched 50 ohm), with penalties for peaking > 0.3 dB, overshoot > 15 %, settling > 3 % (after 7 ns), |gain at 2 MHz| > 0.5 dB, DC differential gain error > 0.5 %, DC common-mode gain > 0.005 (CMRR), offset sensitivity K below the target, |V(pin)| at 1 mA > 4.5 V; LMH6702 only: R4, R6 >= 100 ohm and R7 >= 40 ohm (datasheet: optimised for Rf = 237 ohm, lower values can ring [V, SNOSA03H 8.1]). DC / offset quantities come from the analytic model of `probe_offset_design.py` (validated against both simulators to 0.01 %).
- Then: E96 / C0G E24 snapping + 900 random discrete neighbours, Monte Carlo ranking of the 20 best (R 1 %, C +-0.25 pF, pass = peak <= 2 dB, overshoot <= 15 %, settling <= 3 %, DC error <= 0.5 %), an R4 / R5 / R6 trim (+-3 E96 steps) to restore a*b = 1, an R9 / R10 / R3' trim so that **K = 20 ... 21 mV per mA** (the offset adjustment of the N2819A image that is planned for the interface board: the displayed offset then equals the real one [?]), and a final 200-run Monte Carlo for capacitor class B (+-0.1 pF) and class C (+-0.25 pF).
- Cross-check: each final set is run in LTspice AND ngspice-46 with `probe_offset_design.py verify --set-json joint_<tag>.json` (AC, 100 mV differential step, offset sweep +-1 mA, CMRR, noise); results `verify_*_run.txt`, `verify_*.json`.
- Not done / interrupted: runs `A22t` / `B22t` (K-window optimisation for R2 = 22 k from scratch) were killed by a tool interruption and are not used; the 22 k rows are the K-matched trims (`A22k`, `B22_final`) of earlier winners (`joint_A22_final.json`, `joint_B22_final.json`).

## A1. Offset capability and input range of the two amplifiers

| Quantity | Variant A (OPA847) | Variant B (LMH6702) |
|---|---|---|
| Datasheet output swing into 100 ohm (min) | +-3.2 V (+-3.4 V typ) [V, `doc\OPA847.pdf`] | +-3.3 V (+-3.5 V typ) [V, TI SNOSA03H table 6.5] |
| Datasheet common-mode input range (min) | +-3.1 V (+-3.3 V typ) [V] | **+-1.9 V** (+-2.2 V typ) [V, SNOSA03H] |
| Supply | +-5 V as drawn | nominal +-4 ... +-6 V, absolute maximum 6.75 V per rail (VS +-6.75 V) [V]; +-5 V is inside the range |
| Input bias (typ / max) | -19 uA / -39 uA | non-inverting -6 / -15 uA, inverting -8 / +-30 uA [V] |
| Input dynamic range of the probe (datasheet swing / (1 + b)) | **+-1.62 V** (22 k row; b = 0.979) | **+-1.19 V** (b = 1.77); the macromodel compresses 1 % at +-1.25 V [V] |
| DC common-mode range (U1 swing / (1 + a), CMIR) | +-1.58 V | +-1.9 V (CMIR-limited) |
| Largest DC differential an IDEAL offset could cancel (simulation, V(oprec) forced) | about 1.5 ... 2.0 V | about 2.0 ... 2.2 V |
| **K_max = R4 b / (1 + b)** (all of the 1 mA into the U1 summing node; input referred) | **504 mV/mA** (22 k set), 337 mV/mA (4k7 set) | **68 mV/mA** (22 k set), 95 mV/mA (4k7 set), 192 mV/mA (wide set) |
| Practical K at <= 0.5 % DC gain error, analytic (`tradeoff_A_run.txt`, `tradeoff_B_run.txt`; R3 + Zs and R4 kept) | 148 mV/mA at R2 = 22 k, 116 mV/mA at 4k7 - BUT re-tuning only the offset parts breaks the flat response of A (verified: K 53 mV/mA gives 9.4 dB peaking in both simulators), so A needs a full re-optimisation for any wider offset | 47 mV/mA (22 k) / 34 mV/mA (4k7) at 0.36 % error; K = 40 mV/mA verified flat (464 MHz, 0 dB peaking, both simulators); K = 50 mV/mA from the joint optimisation (B-wide below) |

Target range: a useful offset of 1x ... 2x the dynamic range (+-1.2 ... +-3 V) is out of reach (it would need 20 ... 50 mA into the summing node). The realistic target is a trim of +-20 ... +-70 mV input referred, the class of the Keysight differential probes N2819A (+-20 mV) and N2818A (+-95 mV). The primary rows use +-20 mV so that the planned N2819A EEPROM image shows the true value [?].

## A2. Variant A (2 x OPA847) - joint design

Final rows (LTspice, true differential; pad 0.15 pF; ngspice in the last column):

| | A-22k (AutoProbe R2 = 22 k) | A-4k7 (AutoProbe R2 = 4k7) |
|---|---|---|
| R1 = R2 | 402 ohm || 2.7 pF | 442 ohm || 3.3 pF |
| R3' (physical R3) / C3 | 953 ohm || 10 pF | 604 ohm || 4.3 pF |
| R4 / C4 | 1.02 k || 8.2 pF | 681 ohm || 4.3 pF |
| R5 | 280 ohm | 392 ohm |
| R6 / C6 | 274 ohm || 2.0 pF | 383 ohm || 1.6 pF |
| R7 / C7 | 52.3 ohm || 0.8 pF | 45.3 ohm || 2.0 pF |
| R9 / R10 / C13 / C16 | 1.27 k / 43.2 / not fitted / 100 nF | 1.82 k / 57.6 / not fitted / 100 nF |
| AutoProbe R2 / C1 | 22 k / 100 nF (unchanged) | 4.7 k / 100 nF |
| R3' + (R10 \|\| R9), a, b, a*b | 994.8 ohm, 1.025, 0.979, 1.003 | 659.8 ohm, 1.032, 0.977, 1.008 |
| -3 dB (LTspice) | **509 MHz** | **463 MHz** |
| peaking / overshoot / settling / gain at 2 MHz | 0.25 dB / 10.2 % / 1.4 % / -0.28 dB | 0.00 dB / 7.3 % / 1.1 % / +0.33 dB |
| worst of two tolerance corners | 497 MHz, 0.29 dB, 12.3 % | 447 MHz, 0.00 dB, 9.6 %, gain +0.50 dB |
| Monte Carlo class C (R 1 %, C +-0.25 pF), f3 5/50/95 %, pass | 393 / 500 / 539 MHz, **90 %** (fails: overshoot up to 17.5 %, peaking up to 0.66 dB) | 355 / 456 / 492 MHz, **98.5 %** (peaking up to 0.48 dB, overshoot 16.8 %) |
| Monte Carlo class B (C +-0.1 pF) | 486 / 509 / 526 MHz, 100 % | 434 / 464 / 482 MHz, 100 % |
| ngspice-46 | 469 MHz, **4.4 dB peaking, 28.7 % overshoot, 9 % settling** | 450 MHz, **4.0 dB, 25.4 %, 9.9 %** |
| K (offset), range at +-1 mA | **20.6 mV/mA, +-20.6 mV** (analytic 20.65; LTspice and ngspice 20.6) | 20.9 mV/mA, +-20.9 mV |
| DC differential gain error / DC CMRR / DC common-mode gain | 0.034 % / 59.6 dB / 0.0020 | 0.049 % / 50.1 dB / 0.0065 |
| \|V(pin)\| at +-1 mA / offset path corner | 1.24 V / 641 Hz | 1.34 V / 593 Hz |
| Zero-offset output (model) / thermal noise of the offset node at the output | -10 mV / 0.41 nV/sqrt(Hz) at 1 MHz | -4 mV / 0.51 nV/sqrt(Hz) |

Files: `joint_A22k.json`, `joint_A47tt.json`, `verify_A22k_run.txt`, `verify_A47tt_run.txt`, `joint_A22k_run.txt`, `joint_A47tt_run.txt`, `joint_A22_final.json` (alternative 22 k set with K = 22.7 mV/mA, class C pass 96.5 %, 519 MHz).
**Disagreement between the simulators [V]:** the OPA847 model gives a flat response in LTspice but 4 dB peaking, 25 ... 29 % overshoot and 9 ... 10 % settling error in ngspice for BOTH rows (known model / simulator problem, sim README). Variant A is therefore **only LTspice-confirmed**; the coordinator's earlier ~130 MHz robust OPA847 optimum (option-1 offset network fixed, R3 free) is much lower than the 463 ... 509 MHz found here with R3', R9, R10 free and tolerance corners in the objective; the difference is probably the larger search space (R3' up to 1 k with Zs only 43 ... 58 ohm) [?] and it is not confirmed by ngspice. Conclusion for A: usable only if the user accepts the model risk; a wider offset than +-20 mV is not robust (joint run `A22w`: K = 52 mV/mA, 482 MHz, but class C pass only 22 %).
DC part (the user priority (i)) is solid in both simulators: gain at 1 Hz equals the gain at 2 MHz within 0.04 ... 0.05 % (LTspice) / 0.10 % (ngspice).

## A3. Variant B (2 x LMH6702) - joint design

| | B-22k (R2 = 22 k) | B-4k7 (R2 = 4k7) | B-22k-wide (R2 = 22 k) |
|---|---|---|---|
| U1, U2 | LMH6702MF (SOT-23-5) | same | same |
| R1 = R2 | 53.6 ohm || 0.7 pF | 56.2 ohm (no cap) | 59.0 ohm (no cap) |
| R3' / C3 | 127 ohm || 2.4 pF | 130 ohm || 3.0 pF | 287 ohm || 3.0 pF |
| R4 / C4 | 107 ohm || 0.9 pF | 174 ohm || 0.8 pF | 357 ohm (no cap) |
| R5 | 64.9 ohm | 82.5 ohm | 97.6 ohm |
| R6 / C6 | 115 ohm || 0.7 pF | 100 ohm (no cap) | 113 ohm || 0.9 pF |
| R7 / C7 | 93.1 ohm || 1.5 pF | 59.0 ohm || 2.0 pF | 59.0 ohm (no cap) |
| R9 / R10 / C13 / C16 | 2.55 k / 63.4 / not fitted / 100 nF | 3.57 k / 80.6 / not fitted / 100 nF | 4.12 k / 130 / not fitted / 100 nF |
| AutoProbe R2 / C1 | 22 k / 100 nF | 4.7 k / 100 nF | 22 k / 100 nF |
| R3' + Zs, a, b, a*b | 188.9 ohm, 0.567, 1.772, 1.004 | 208.8 ohm, 0.833, 1.212, 1.01 | 413.0 ohm, 0.864, 1.158, 1.001 |
| -3 dB (LTspice = ngspice) | **529 MHz** | **610 MHz** | **393 MHz** |
| peaking / overshoot / settling / gain at 2 MHz | 0.00 dB / 3.5 % / 0 % / -0.30 dB | 0.03 dB / 7.7 % / 0 % / +0.12 dB | 0.04 dB / 5.1 % / 0 % / -0.12 dB |
| worst of two tolerance corners | 522 MHz, 0.00 dB, 3.6 % | 608 MHz, 0.09 dB, 8.5 % | 389 MHz, 0.06 dB, 5.3 % |
| Monte Carlo class C, f3 5/50/95 %, pass | 487 / 532 / 568 MHz, **100 %** | 601 / 612 / 622 MHz, **100 %** (peak <= 0.2 dB) | 375 / 392 / 410 MHz, **100 %** |
| Monte Carlo class B | 513 / 529 / 545 MHz, 100 % | 605 / 610 / 617 MHz, 100 % | 386 / 392 / 400 MHz, 100 % |
| K, range at +-1 mA | **20.4 mV/mA, +-20.4 mV** | 20.6 mV/mA, +-20.6 mV | **50.1 mV/mA, +-50 mV** |
| DC differential gain error / DC CMRR | 0.13 % / 55.1 dB | 0.11 % / 55.9 dB | 0.19 % / 47.0 dB |
| \|V(pin)\| at +-1 mA / offset corner | 2.32 V / 342 Hz | 2.07 V / 388 Hz | 3.56 V / 225 Hz |
| Noise of the offset node at the output (1 MHz) | 0.36 nV/sqrt(Hz) | 0.53 nV/sqrt(Hz) | 0.66 nV/sqrt(Hz) |

Files: `joint_B22_final.json`, `joint_B47t.json`, `joint_B22w.json`, `verify_B22_run.txt`, `verify_B47t_run.txt`, `verify_B22w_run.txt`.
**Simulator agreement [V]:** LTspice and ngspice-46 give identical AC, step, offset and noise numbers for the LMH6702 model (to the printed digits) - the model converts cleanly. Variant B is the more trustworthy one.
Compared with the coordinator's earlier hand set (R3 76.8 + 73.8, R4 = R5 = R6 = 150, R1 = R2 = 100, R7 = 49.9, no capacitors: 469 MHz, 4.7 % overshoot) the joint designs reach 529 ... 610 MHz with similar overshoot, at the price of small capacitors (0.7 ... 3 pF) and R4 / R6 values of 100 ... 357 ohm.
**LMH6702 caveats [V/?]:** (i) the datasheet optimises the part for Rf = 237 ohm and warns that lower values can ring; the 22 k / 4k7 rows use R4 = 107 / 174 ohm and R6 = 115 / 100 ohm, which the typical-curve macromodel does not punish [?] - the real part may peak; the wide row uses R4 = 357 ohm (R6 113 ohm). Measure the step response before trusting it, spare values: R4 / R6 150 ... 237 ohm. (ii) The model's R42 = 80 ohm is the non-inverting setting; stage 1 is non-inverting, stage 2 is a difference stage (the inverting input is used for feedback) [?]. (iii) Output current: 3.3 V into R7 + 50 ohm is far below the 50 mA minimum [V]. (iv) CMIR +-1.9 V min limits the DC common mode to +-1.9 V (A: +-1.58 V by the U1 swing). (v) availability of the SOT-23-5 variant unchecked.

## A4. Which AutoProbe-board row applies, EEPROM, comparison

- **R2 = 22 k (probably soldered, user, 2026-12-18) -> use the 22 k column.** Keep R2 = 22 k, C1 = 100 nF (22 k gives the largest K for a given |V(pin)|, but also the highest voltage swing; with the K = 20 mV/mA designs the pin voltage stays below 2.4 V). R2 = 4k7 costs little: the 4k7 rows reach the same K with R9 / R10 / R3' retuned (A 463 MHz, B 610 MHz); **if the user prefers to change R2, 4k7 (the value already in the PCB / BOM) is the better choice for B (610 MHz, K 20.6) - no reason for any other value.**
- **EEPROM:** none programmed yet -> program the **N2819A image** (offset adjustment +-20 mV, float 0.02) [?]; K = 20 ... 21 mV/mA in all primary rows matches it. The wide row (B-22k-wide, K 50 mV/mA) shows a value 2.5x too small with that image. Attenuation (10:1 of the type vs gain 1 of the probe): override in the scope channel menu - unknown whether possible (user: probably) [?].
- **Comparison:**

| | Variant A (OPA847) | Variant B (LMH6702) |
|---|---|---|
| -3 dB, 22 k / 4k7 row (LTspice) | 509 / 463 MHz | 529 / 610 MHz |
| ngspice cross-check | DISAGREES (4 dB peaking, 25 ... 29 % overshoot) | identical |
| Monte Carlo class C pass | 90 % / 98.5 % | 100 % / 100 % |
| Offset K (primary) | +-20.6 / +-20.9 mV | +-20.4 / +-20.6 mV |
| K_max / wider offset | 504 mV/mA ideal, but not robust beyond +-20 mV | 68 ... 192 mV/mA ideal, +-50 mV verified (393 MHz) |
| Input dynamic range | +-1.62 V | +-1.19 V |
| DC gain error / CMRR | 0.03 ... 0.05 % / 50 ... 60 dB | 0.11 ... 0.13 % / 55 dB |
| Parts changed | R1 ... R7, R9, R10 + 6 capacitors, remove C13 | the same + both ICs, 0 ... 7 capacitors |
| Main risk | model disagreement; stability at noise gain 2 (OPA847 minimum stable gain about 12) | Rf below the datasheet optimum; SOT-23-5 on SOT-23-6 footprint |

Recommendation: **build Variant B first** (simulators agree; larger Monte Carlo margin); keep Variant A as the no-IC-change alternative but expect to tune the capacitors on the bench.

## A5. Open questions (new)

1. Real step / frequency response of both variants (no measurement yet); particularly LMH6702 with Rf < 237 ohm and the OPA847 at noise gain 2.
2. Does the scope scale the offset by the emulated type (N2819A: +-20 mV per +-1 mA)? A measurement of pin 3 voltage versus displayed offset decides.
3. Is the pad capacitance (0.15 pF assumed) realistic? It changes the small capacitors (0.7 ... 3 pF) strongly.
4. If a wider offset (+-50 ... +-70 mV) is wanted: B-22k-wide is verified; the EEPROM image then needs a different offset float (not editable in a recognised type [?]) or the display is simply scaled 2.5x.

# PART II - HISTORY: single-ended OPA847 study (superseded; kept for the offset theory)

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
- `doc\BOM_VARIANT_A_OPA847.csv`, `doc\BOM_VARIANT_B_LMH6702.csv` (current); the earlier `BOM_OFFSET_NETWORK.csv` is archived (`D:\Ansys_proj\_ARCHIVE\2026-12-23_superseded_by_variant_boms\...`); `doc\offset_verify_L.png`.

## 12. Sources

US 5,939,875 (`Autoprobe\US5939875.pdf`); EEVblog "Agilent probe interface (AutoProbe and Probe Id)" (`Autoprobe\Agilent probe interface ... Page 1.pdf`); electronicprojectsforfun "Hacking Keysight Autoprobe EEPROMs" (`Autoprobe\Hacking Keysight Autoprobe EEPROMs - Electronic Projects for Fun.pdf`); Keysight N2795A/96A/97A data sheet 5990-6480; Keysight 1130A product page (dynamic +-2.5 V, offset +-12 V); 1152A user guide 9018-40052 (`keysight.com/us/en/assets/9018-40052/user-manuals/9018-40052.pdf`, text via manualzz); Keysight 1156A/1157A/1158A (1158A product page: +-15 V offset, 5 Vpp); Keysight N2818A / N2819A data sheet 5990-4753 (`assets.testequity.com/te1/Documents/pdf/N2818A-N2819A-ds.pdf`: offset adjustment -95 ... +95 mV / -20 ... +20 mV); TI OPA847 data sheet (`doc\OPA847.pdf`: swing +-3.4 V typ / +-3.2 V min into 100 ohm, CMIR +-3.3 V typ / +-3.1 V min, bias -19 uA typ, en 0.85 nV/sqrt(Hz)); `Autoprobe\memory\*` EEPROM dumps and `Agilent_1152A_Smart_Probe_Patch-main.zip` (circuitvalley).

## User decision 2026-12-23

The user builds **Variant A (OPA847) first** because the parts (OPA847) are already in stock; **Variant B (LMH6702) stays as the second option**. Build notes for A: use the block for the AutoProbe-board R2 actually soldered (measure it; 22 k row = R1=R2 402 + 2.7 pF, R3 953 + 10 pF, R4 1.02 k + 8.2 pF, R5 280, R6 274 + 2 pF, R7 52.3 + 0.8 pF, R9 1.27 k, R10 43.2, C13 not fitted); prefer C0G capacitors with +-0.1 pF tolerance (class B: 100 % Monte Carlo pass vs 90 % for class C); the 22 k alternative with K = 22.7 mV/mA passes 96.5 % at class C (joint_A22_final.json); ngspice disagrees (4 dB peaking) -> order spare capacitor values around each C and tune on the first board while watching a step response; not measured.
