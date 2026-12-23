# PARASITICS_EXTRACTION: board parasitics of the diff-probe (Q3D Extractor + HFSS), 2026-12-23

Status: **simulation only** (nothing measured). Evidence labels: **[V]** verified from solver logs/data (file given), **[O]** observed in the board/repository files, **[?]** assumption or not verified.
Author: HFSS/EM domain agent. Working folder (all scripts, models, raw results): `D:\Ansys_proj\diff_probe_sim\parasitics\`. Library copy (scripts + tests + small results + MANIFEST):
`D:\Ansys_proj\KnowledgeBase_sim_tools\scripts\library\q3d\diffprobe_parasitics_q3d\` and `...\library\hfss\diffprobe_parasitics_hfss\`.

## 0. Answers (short)

All numbers are extracted from the KiCad board of 2025-05-21 with the stackup of section 1; none is measured. "Populated" = pads + a mounted 0402 body (alumina eps 9.8, end caps) **[?]**; "pads only" = bare copper.

1. **Summing nodes of U1 / U2 (structure 1).** The extracted capacitance across a place is only **2 ... 30 % of the assumed 0.15 pF for bare pads and 10 ... 49 % for populated places** (`R3 3.1 / 15.7 fF`, `R4 10.3 / 23.9`, `R5 44.4 / 73.8`, `R6 7.6 / 20.7`, `R1 18.5 / 44.9`, `R2 18.0 / 44.4`, `R7 6.6 / 31.2 fF`, pads only / populated, section 3.1). What the old model did not contain at all are the **capacitances to ground of every node: u1m (U1 summing node) 0.53 pF, u2m 0.34 pF, u1out 0.36 pF, out 0.76 pF, in_p / in_n 0.25 / 0.22 pF, pad_p / pad_n 0.27 pF each**, and the **series inductance of the copper between the IC pads and the passive pads: U1 summing node 2.1 nH (to R4) / 2.7 nH (to R3), U2 summing node 0.8 nH (R5) / 1.8 nH (R6), input traces 2.4 nH (IN_P) / 2.0 nH (IN_N), U2 output 2.3 / 2.5 nH (R6 / R7)** (Q3D branch self values at 500 MHz, table 3.3; the analytic microstrip estimate is 1.4 ... 2.1 x larger).
2. **Input structure (structure 2).** J1 pad to ground 0.27 pF per pad (R places open and all other nets AC ground), pad_p - pad_n coupling 28.5 fF, differential input capacitance of the open nose 0.17 pF (R1/R2 open, remaining nets floating), series L J1 pad -> R1/R2 pad 0.84 nH, R -> amplifier pin 2.4 / 2.0 nH. HFSS (8 ports, 0.05 ... 2 GHz) agrees with Q3D on the capacitances to 4 ... 13 % (large terms) and 3 ... 8 fF (small mutuals); the inductances are not identifiable from that S8P (section 4).
3. **Output launch R7 -> J4 (structure 3): NO, it does not matter at 600 MHz.** The 45 mm trace is a **55 ohm line with 0.266 ns delay** (HFSS 2-port fit): |S21| = -0.19 dB, |S11| = -17.5 dB at 600 MHz (-0.04 / -29 dB at 100 MHz, -0.48 dB / -13.8 dB at 2 GHz), shunt end capacitances < 3 fF. In the probe circuit (final netlists, design 0) adding the line moves f3 by +2 MHz (A) / +6 MHz (B) and the overshoot by +0.6 / +0.8 % (section 5.1).
4. **Effect on your chosen designs (final netlists, LTspice, true differential drive, 50 ohm scope):** variant A row 0 (R2 = 22 k) goes from f3 509 MHz / 0.25 dB peaking / 10.2 % overshoot to **752 MHz / +13.4 dB resonance at 676 MHz / 23.5 %** (the optimised OPA847 compensation does not survive the real parasitics; which capacitors to re-tune: C4 8.2 -> 6.2 pF or C1 = C2 2.7 -> 2.0 pF give 565 / 524 MHz, 1.0 / 0.5 dB, 17 % overshoot but with a cliff within 10 %, section 5.5); variant B row 0 goes from 529 MHz / 0 dB / 3.5 % to **712 MHz / 0.34 dB / 15.9 %** (C6 0.7 -> 1.8 pF restores a flat response, 577 MHz, 3.9 % overshoot, section 5.5). Row-by-row table in section 5.
5. **Not verified** ([?]): all L values (Q3D branch inductances vs analytic vs HFSS differ by up to 2x, the conclusion for A is robust to +-30 % of L and C, for B it is graded), the body model of the 0402 parts, IC package capacitances (inside the amplifier macromodels), the OPA847 macromodel near instability (LTspice only; ngspice disagreed for the original A netlist), the HPC/instruments were not used.

Sections: 1 inputs and methods; 2 audits and convergence; 3 structure 1; 4 structure 2; 5 structure 3 and effect on A / B; 6 sensitivity; 7 caveats; 8 files and reproduction. Execution: all local, no HPC job was needed.


## 1. What was extracted and how

| Item | Value / source |
|---|---|
| Board | `C:\Users\RWache\OneDrive - Rockwell Automation, Inc\Simulation tools\kicad_proj\diff-probe\kicad\diff-probe.kicad_pcb` (49.2 x 20.5 x 1.6 mm, 2 copper layers, file of 2025-05-21, rev 0.2; frozen copy `D:\Ansys_proj\diff_probe_sim\parasitics\inputs\diff-probe.kicad_pcb`, SHA-256 `41C81732E2A4D22BC2C27E9912E17BB814747F0E4C342C4EA26A6A94B7D7A56C`) **[O]** |
| Stackup | F.Cu 35 um / core 1.51 mm / B.Cu 35 um (KiCad stackup block) **[O]**; solder mask not in the baseline model (sensitivity run) |
| Core permittivity | **Dk 4.6, Df 0.016 at 1 GHz** = Kingboard KB-6164 (JLCPCB "FR4 TG135"), `D:\Ansys_proj\Mechanical_Hardware_Database\MATERIAL_PARAMETERS_LAMINATES.md` (card L1 p.1) **[V]**; the JLCPCB impedance sheet of the repository (`...\diff-probe\Controlled Impedance PCB Layer Stackup- JLCPCB.pdf`) also lists core Dk 4.6 **[V]**. The KiCad file says 4.5 / 0.02 (generic) **[O]** and is not used (Dk +-10 % sensitivity covers it). |
| Solder mask (sensitivity only) | JLCPCB sheet: Dk 3.8, 12.7 um over traces, 20 um over laminate **[V]** (the KiCad file says 3.3 / 10 um **[O]**) |
| Copper | 35 um, sigma 5.8e7 S/m (AEDT library copper) **[?]** (plated copper is somewhat lower; irrelevant for C, small effect on R only) |
| 0402 body (sensitivity / populated case) | 1.0 x 0.5 x 0.35 mm alumina eps 9.8 between 0.2 mm end caps **[?]** (generic chip-resistor construction; no vendor datasheet value used) |

Method (all in AEDT 2026.1.4, PyAEDT 1.3.0, one local non-graphical session at a time, nothing sent to HPC):

1. **Geometry from KiCad, not from a library import.** `kicad_pcb_model.py` reads pads, tracks, vias and zone fills; `diffprobe_geom.py` builds shapely polygons per layer and net; `build_q3d_window.py` extrudes them to one solid per connected copper component of each net (pads + tracks + zone-fill pieces of both layers united with the via barrels), the laminate is one block with via holes, nets are assigned by KiCad net name. The pyedb route (IPC-2581 -> EDB -> `export_q3d`) was tried first and **failed**: the SIwave 3D export wrote only the GND net (`work\failed_runs\AMPNOSE_b1_siwave_export_GND_only`); the EDB route is used only for the HFSS models.
2. **Q3D Extractor**: capacitance solve (CG), adaptive frequency 500 MHz (quasi-static, C does not depend on frequency here), `PerError` 0.5 %, up to 15 passes; AC R/L solve at 500 MHz (`PerError` 1 %) with one source (passive pad) and one sink (IC pad) per branch of each signal net (12 branches), all other nets are ground nets.
3. **HFSS** (3D from the cut EDB, vertical 50 ohm lumped ports between B.Cu and the pad): 8-port model of the input nose (R places open) and 2-port model of the output launch (R7 pad -> J4 pad), 0.05 ... 2 GHz, interpolating sweep.
4. **Lumped network**: the Maxwell capacitance matrix is reduced to the SPICE nodes (GND, V+, V-, LED net and the DIS pads (tied to V+ as in the SPICE model) = AC ground; floating-net elimination for the "DIS floating" variant), `extract_lumped.py`.
5. **LTspice**: copies of the two final netlists with the assumed `padc = 0.15 pF` replaced by the extracted C network, the coupled branch inductances and (final netlists) the output line; analysis procedure identical to `make_variant_cir.py` (true differential drive, f3 relative to the 2 MHz gain).

Windows (KiCad coordinates, mm; margins >= 2.5 mm = 1.5 x board thickness):

| Window | x0, y0 - x1, y1 | Purpose |
|---|---|---|
| AMPNOSE | 122.7, 91.0 - 141.0, 106.0 | structures 1 + 2: J1 nose, R1/R2, U1/U2 pads, R3..R7 |
| SUM | 130.0, 92.5 - 140.0, 105.5 | structure 1 only, reduced window for the sensitivity runs |
| OUTJ4 | 158.0, 93.0 - 177.0, 103.0 | last 14 mm of the output trace + J4 pads (Q3D, C' / C0') |
| OUTPUT | 135.5, 90.0 - 177.0, 108.0 | whole output path R7 -> J4 (HFSS) |

## 2. Audits and convergence evidence (before any number was used)

**Continuity audit (AGENTS.md section 6)**, `continuity_audit.json` next to every model, scripts `continuity_audit.py` / `hfss_continuity_check.py`. Three levels:
(a) KiCad geometry: every critical net (PAD_P/N, IN_P/N, U1M, U1OUT, U2M, OUT, OUTPAD) is ONE connected copper component of its window; every pad of the window lies on its own net copper; no two nets closer than 0.05 mm on one layer;
(b) built Q3D model: the objects of each AEDT net are one touching component (`identify_touching_conductors`), no object of one net touches another net, the number of model components per net equals the KiCad geometry, every pad centre of the window lies inside a solid of its own net (body-at-position test), Q3D itself refuses a net that is not one connected conductor;
(c) result level: Maxwell matrix symmetric, positive diagonal, non-positive off-diagonal, non-negative row sums, no isolated net; HFSS: S21 between two ports of the same net at 50 MHz must be above -0.5 dB, between different nets below -30 dB.

| Model | Audit file | Verdict |
|---|---|---|
| Q3D AMPNOSE_t1 (pads only) | `D:\Ansys_proj\diff_probe_sim\parasitics\q3d\AMPNOSE_t1\continuity_audit.json` | PASS, 14 of 14 checks true **[V]** |
| Q3D AMPNOSE_body, AMPNOSE_rl, SUM_base, SUM_body | `...\q3d\<run>\continuity_audit.json` | PASS: AMPNOSE_body 14 / 14, AMPNOSE_rl 9 / 9 (geometry + model levels), SUM_base 14 / 14 (after a name-matching bug of the audit was fixed in the code), SUM_body 14 / 14 **[V]**; OUTJ4_base 13 / 13 **[V]** (row below) |
| Q3D OUTJ4_base | `...\q3d\OUTJ4_base\continuity_audit.json` | PASS, 13 of 13 checks **[V]** |
| HFSS nose8 (8 ports) | `...\hfss3d\nose8\continuity_audit.json` | PASS: same-net port pairs -0.00 dB, all other pairs -62 ... -106 dB at 50 MHz **[V]** |
| HFSS out3 (R7 -> J4) | `...\hfss3d\out3\continuity_audit.json` | PASS: S21 R7 pad - J4 pad -0.02 dB at 50 MHz **[V]** |
| HFSS out2 (first output model) | `...\work\failed_runs\hfss3d_out2_window_cut_trace_INVALID\` | **FAIL, results withdrawn**: the window (y <= 103) cut the output trace route (it runs at y = 105.16 for 17 mm): geometry audit `each_critical_net_is_one_component` FAILED (`/OutPad` 2 components); the S21 = -0.04 dB at 50 MHz "passed" because the EDB cutout kept the trace but not its ground reference, which gave a wrong 116 ohm line (-1.9 dB at 600 MHz). Window widened to y 90 ... 108 (out3). KB row 143 |

**Convergence evidence from the solver's own profile files (not from "Finished")**, `convergence_evidence.txt` next to every run:

| Run | Solve | Result of the adaptive loop | Mesh | Time (cores) |
|---|---|---|---|---|
| Q3D AMPNOSE_t1 | C, 500 MHz, PerError 0.5 % | 14 passes, footnote "Adaptive Passes converged" | 825,358 elements | 21.6 min |
| Q3D AMPNOSE_body | C populated | 14 passes, converged | 853,866 | 19.2 min |
| Q3D AMPNOSE_air | C0 (all dielectric = vacuum) | 6 passes, converged | | 1.4 min |
| Q3D AMPNOSE_rl | AC R/L 500 MHz, PerError 1 % | 4 passes, converged | | 1.2 min |
| Q3D OUTJ4_base / _air | C | 14 / 6 passes, converged | 356,346 | 5.1 / 0.6 min |
| Q3D SUM_base | C | 11 passes, converged (solver warning "Bad quality triangles" in the mesh, see section 7) | 278,338 | 6.1 min |
| HFSS nose8 | 8 ports, adaptive 2 GHz, 40-point interpolating sweep 0.05 ... 2 GHz | 4 passes, Max Mag. Delta S 0.254 -> 0.0365 -> **0.0120** (target 0.02), converged | 55,833 tetrahedra | 5.9 min |
| HFSS out3 | 2 ports, 60-point interpolating sweep 0.05 ... 2 GHz | 6 passes, Max Mag. Delta S 1.68 -> 0.476 -> 0.279 -> 0.0736 -> **0.0174** (target 0.02), converged | 106,309 tetrahedra | 20.8 min |

Independent check of the Q3D numbers with a different window and a different mesh: the reduced window SUM (278 k elements) gives the same place and node values as AMPNOSE (825 k elements) within **0.6 ... 1.7 %** for R3 ... R7 and **0.5 ... 1.4 %** for the nodes u1m, u1out, u2m, out (nodes whose nets leave the SUM window - in_p, in_n, oprec, outpad - differ by 11 ... 27 % as expected) **[V]**; the populated runs SUM_body vs AMPNOSE_body agree for R3 ... R7 to 0.2 ... 0.7 % **[V]** (`sensitivity_table.py --base q3d\AMPNOSE_t1\C_maxwell_fF.csv --cases SUM=...`).
Q3D versus HFSS at 50 MHz (HFSS Y-parameters of the grouped ports): capacitance to ground PAD_P 281 vs 269 fF (+4 %), PAD_N 283 vs 270 (+5 %), IN_P 300 vs 264 (+13 %), IN_N 281 vs 246 (+14 %); pad_p - pad_n 32.1 vs 28.6 fF; across R1 / R2 26.6 / 26.2 vs 18.5 / 18.1 fF; cross pairs 3.3 vs 2.8 fF **[V]** (`work\nose_fit.json`). The HFSS values are systematically higher because the vertical lumped ports add their own capacitance and the S-parameter extraction resolves a capacitance only to about +-10 fF at 50 MHz (|S21| ~ 1e-3); Q3D (boundary-element) is the primary source for capacitances.

## 3. Structure 1: the two summing (inverting-input) nodes with R3 ... R6 / C3 ... C6 and the IC pads

Model: window AMPNOSE (figure `parasitics_figures\window_AMPNOSE_Fcu.png`, F.Cu; the same copper also holds structure 2). Nets: U1M = `Net-(U1--)` (U1.4, R3.2, R4.1), U1OUT = `Net-(R4-Pad2)` (U1.1, R4.2, R5.1), U2M = `Net-(U2--)` (U2.4, R5.2, R6.1), OUT (U2.1, R6.2, R7.1), OPREC (R3.1 ...), IN_P (R1.2, U2.3), IN_N (R2.2, U1.3), PAD_P / PAD_N (J1 pads, R1.1 / R2.1), V+ / V- (rails, merged to AC ground like in the SPICE netlist), the two unconnected DIS pads (tied to V+ as in the SPICE model; "floating" variant changes the values by < 1 %), the LED net (AC ground). Extraction frequency: C quasi-static (solved at 500 MHz), L at 500 MHz.

### 3.1 Capacitance across each resistor place (replacement of the assumed 0.15 pF), per place

| place | nodes | pads only [pF] | populated 0402 [pF] | assumed [pF] | ratio populated / assumed |
|---|---|---:|---:|---:|---:|
| R1 | pad_p - in_p | 0.0185 | 0.0449 | 0.15 | 0.30 |
| R2 | pad_n - in_n | 0.0180 | 0.0444 | 0.15 | 0.30 |
| R3 | oprec - u1m (stage-1 gain resistor) | 0.0031 | 0.0157 | 0.15 | 0.10 |
| R4 | u1m - u1out (stage-1 feedback) | 0.0103 | 0.0239 | 0.15 | 0.16 |
| R5 | u1out - u2m (stage-2 input) | 0.0444 | 0.0738 | 0.15 | 0.49 |
| R6 | u2m - out (stage-2 feedback) | 0.0076 | 0.0207 | 0.15 | 0.14 |
| R7 | out - outpad (output series) | 0.0066 | 0.0312 | 0.15 | 0.21 |

These are the node-to-node capacitances of the lumped network (they contain the coupling of the traces leaving the pads, not only the pad pair). "Populated" adds a 1.0 x 0.5 x 0.35 mm alumina body (eps 9.8 **[?]**) between 0.2 mm end caps on the pads (+13 ... +29 fF per place). The part's own capacitance of a real thick-film 0402 resistor is not given in any datasheet of the knowledge bases **[?]**; a bracket of 15 ... 75 fF per place (populated column) is therefore the honest answer, and the final netlists use the populated column.
The R5 place is special: the U1 output trace and the U2 summing-node trace run side by side (44 fF coupling from the traces alone).

### 3.2 Capacitance of each node to ground (new; the old netlist had none) and all node-to-node pairs >= 1 fF

| node | C to AC ground [pF] (GND, V+, V-, DIS pads tied to V+) |
|---|---:|
| in_n | 0.2247 |
| in_p | 0.2547 |
| oprec | 0.6530 |
| out | 0.7637 |
| outpad | 0.3618 |
| pad_n | 0.2698 |
| pad_p | 0.2689 |
| u1m | 0.5349 |
| u1out | 0.3635 |
| u2m | 0.3422 |

Node-to-node capacitances (all pairs >= 1 fF, populated, DIS tied):

| node a | node b | C [fF] |
|---|---|---:|
| u1out | u2m | 73.8 |
| in_p | pad_p | 44.9 |
| in_n | pad_n | 44.4 |
| out | outpad | 31.2 |
| pad_n | pad_p | 29.3 |
| u1m | u1out | 23.9 |
| out | u2m | 20.7 |
| oprec | u1m | 15.7 |
| in_p | u2m | 14.3 |
| in_n | u2m | 13.6 |
| in_n | u1m | 9.8 |
| in_n | u1out | 5.0 |
| in_n | in_p | 3.6 |
| in_p | pad_n | 3.1 |
| in_n | pad_p | 3.1 |
| out | u1out | 2.7 |
| in_p | out | 1.7 |
| pad_p | u2m | 1.4 |
| pad_n | u2m | 1.3 |
| pad_n | u1m | 1.0 |

Reading: the summing nodes u1m / u2m carry 0.53 / 0.34 pF to ground (the old model: only the 0.15 pF across the places), the output node `out` 0.76 pF. `oprec`, `out`, `outpad` nets leave the window; their values are lower bounds of the full-board node capacitance (outpad is replaced by the measured output line, section 5).

### 3.3 Series inductance of the copper between the IC pads and the passive pads (coupled branch inductances)

Q3D AC R/L, one source at the passive pad and one sink at the IC pad per branch, ground planes free (induced currents), 500 MHz, R about 0.08 ... 0.2 ohm per branch:

| branch (net: source pad -> sink IC pad) | Q3D self L [nH] (500 MHz) | note |
|---|---:|---|
| IN_N: R2_2 | 2.00 | in_n -> in_n_ic |
| IN_P: R1_2 | 2.36 | in_p -> in_p_ic |
| OUT: R6_2 | 2.26 | out -> out_ic |
| OUT: R7_1 | 2.49 | out_r7 -> out_ic |
| PAD_N: R2_1 | 0.84 | pad_n -> pad_n_j |
| PAD_P: R1_1 | 0.84 | pad_p -> pad_p_j |
| U1M: R3_2 | 2.66 | u1m_r3 -> u1m_ic |
| U1M: R4_1 | 2.13 | u1m -> u1m_ic |
| U1OUT: R4_2 | 0.56 | u1out -> u1out_ic |
| U1OUT: R5_1 | 0.95 | u1out_r5 -> u1out_ic |
| U2M: R5_2 | 0.80 | u2m -> u2m_ic |
| U2M: R6_1 | 1.84 | u2m_r6 -> u2m_ic |

Coupling coefficients between the branches of one net:

| same-net branch pair | k (Q3D) |
|---|---:|
| OUT R6_2 / OUT R7_1 | 0.94 |
| U1M R3_2 / U1M R4_1 | 0.93 |
| U1OUT R4_2 / U1OUT R5_1 | -0.07 |
| U2M R5_2 / U2M R6_1 | 0.43 |

Cross-checks of these values (honest range, because the 3D "partial L with induced plane current" is not identical to the loop L of a trace over a plane):
- electrostatic relation L = mu0 eps0 l^2 / C0 with the air-filled Q3D run (`AMPNOSE_air`): IN_P 2.31 nH, IN_N 2.11 nH (Q3D R/L: 2.36 / 2.00 nH, +2 / -5 %) **[V]**;
- analytic microstrip loop estimate L' = Z0air / c (`path_lengths.py`, h = 1.545 mm): IN_P 3.28, IN_N 2.81, J1 -> R1/R2 pad 1.80, U1.4 -> R4.1 2.65 nH, i.e. 1.4 ... 2.1 x the Q3D values (+-30 %, ignores the plane edge and the tight mutual coupling of neighbouring traces) **[?]**;
- HFSS 8-port S-parameters (nose8) with the Q3D capacitances fixed: fitted L(IN_P / IN_N / J1 -> R1 / R2) = 3.9 / 3.6 / 2.5 / 2.5 nH without, 1.5 / 1.2 / 0 / 0 nH with a common port inductance of 1.25 nH; the residual rms |dS| is 0.0047 vs 0.0044, i.e. the S8P **cannot discriminate** between them (`fit_nose_hfss.py`, `work\nose_fit.json`) **[V that it is not identifiable]**.
Consequence: the SPICE studies below scale all L by 0.7 ... 1.3 and show the contribution of each group of traces. Same-net branches share copper (k = 0.93 U1M, 0.94 OUT, 0.43 U2M, -0.07 U1OUT); k between different nets is below 0.19 (written as K statements above 0.05).

## 4. Structure 2: the input structure (J1 card-edge pads -> R1 / R2 -> IN_P / IN_N -> U2.3 / U1.3), open nose

Geometry: figure `window_AMPNOSE_Fcu.png` (left part). The traces from R1.2 / R2.2 to U2.3 / U1.3 are 0.1524 mm wide and 3.73 / 3.20 mm long (`work\path_L.json`). Nothing is attached at J1 (DUT side open).

| Quantity (Q3D, pads only) | Value |
|---|---|
| J1 pad (PAD_P / PAD_N) to ground, R places open and IN nets / all other nets floating (HFSS-like) | 0.289 / 0.288 pF |
| same, other nets AC ground (as in the SPICE netlist) | 0.267 / 0.267 pF |
| pad_p - pad_n coupling | 28.9 fF (floating neighbours) / 28.5 fF |
| differential input capacitance C12 + g1 g2 / (g1 + g2), open nose | **0.173 pF** (common-mode capacitance, both pads to ground 0.578 pF) |
| IN_P / IN_N to ground (trace + U2.3 / U1.3 pad) | 0.251 / 0.222 pF |
| coupling across R1 / R2 place | 18.5 / 18.0 fF pads, 44.9 / 44.4 fF populated |
| pad_p - in_n, pad_n - in_p, in_p - in_n | 2.8, 2.8, 4.6 fF |
| series L: J1 pad -> R1.1 / R2.1 | 0.84 / 0.84 nH (Q3D); 1.8 nH analytic |
| series L: R1.2 / R2.2 -> U2.3 / U1.3 | 2.36 / 2.00 nH (Q3D); 3.3 / 2.8 nH analytic |

HFSS (8 vertical 50 ohm lumped ports under J1.P$1, J1.P$2, R1.1, R2.1, R1.2, R2.2, U2.3, U1.3, R places open, 0.05 ... 2 GHz): `D:\Ansys_proj\diff_probe_sim\parasitics\hfss3d\nose8\nose8.s8p`; the lumped model (Q3D C network + series L + port inductance) reproduces it with an rms deviation of |dS| = 0.0044 (max 0.017) over 0.1 ... 2 GHz **[V]**. At 50 MHz the S21 between J1 pad_p and pad_n is -62.7 dB, i.e. the 29 ... 32 fF coupling.

## 5. Structure 3 and the effect on the probe response

### 5.1 Output launch R7 pad -> output trace -> J4 pad

The trace is about 45 mm long electrically (0.266 ns at 169 mm/ns), with a horizontal run at y = 105.16 mm; figure `window_OUTPUT_Fcu.png`. HFSS 2-port (ports at the R7.2 and J4.1 pads, window x 135.5 ... 177, y 90 ... 108 mm, the SMA body is not modelled): `hfss3d\out3\out3.s2p`; the ideal-line fit (`fit_output_hfss.py`, complex-S residual rms 0.044; `work\out_fit.json`) gives **Z0 = 55.5 ohm, TD = 0.266 ns (eps_eff 3.15), loss 0.195 dB/GHz, shunt end capacitances 2 fF and 0.7 fF (zero within the fit)**.

| f [GHz] | S11 [dB] | S21 [dB] | group delay [ns] |
|---|---:|---:|---:|
| 0.1 | -29.0 | -0.04 | 0.270 |
| 0.3 | -21.1 | -0.11 | 0.266 |
| **0.6** | **-17.5** | **-0.19** | 0.261 |
| 1.0 | -18.6 | -0.23 | 0.263 |
| 1.5 | -28.4 | -0.24 | 0.269 |
| 2.0 | -13.8 | -0.48 | 0.261 |

Cross-check by Q3D (OUTJ4 window, last 20 mm of the trace): C' = 60.9 fF/mm with FR4, C0' = 23.4 fF/mm in air -> eps_eff 2.60, Z0 = 88 ohm and TD (45 mm) = 0.242 ns. TD agrees with HFSS (0.266 ns, -9 %); the Q3D 88 ohm is a quasi-static value of a truncated window and is not trusted over the HFSS fit **[?]** (with a 88 ohm line instead the f3 of A / B changes by +3 / -3 MHz relative to the no-line case, section below). The first HFSS output model (window y <= 103 mm) gave a wrong 116 ohm line because the window cut the ground reference of the horizontal run (audit FAIL, withdrawn, section 2).
**Answer: no. At 600 MHz the launch changes the amplitude by 0.19 dB, reflects -17.5 dB and adds the delay of a 55 ohm line; in the probe circuit it moves f3 by +2 / +6 MHz (A / B) and the overshoot by +0.6 / +0.8 %.**

| Final netlist, design 0 | f3 [MHz] | peak [dB] | overshoot [%] | rise [ps] |
|---|---:|---:|---:|---:|
| A, no output line (R7 straight to the scope) | 749.4 | 13.32 | 22.88 | 863 |
| A, line 55.5 ohm / 0.266 ns (HFSS) | 751.6 | 13.36 | 23.48 | 874 |
| A, line 88 ohm / 0.242 ns (Q3D) | 752.7 | 12.82 | 21.99 | 932 |
| B, no output line | 706.1 | 0.27 | 15.14 | 572 |
| B, line 55.5 ohm / 0.266 ns (HFSS) | 712.0 | 0.34 | 15.94 | 568 |
| B, line 88 ohm / 0.242 ns (Q3D) | 702.7 | 0.39 | 16.12 | 567 |

(`lt_cases\{A,B}_final_{noline,z88}.cir`, `run_variant_ltspice.py`; the scope is 50 ohm, the line ends in it.)

### 5.2 Effect of the extracted parasitics on the two chosen designs (LTspice, final netlists)

Netlists (new files, originals untouched): `C:\Users\RWache\OneDrive - Rockwell Automation, Inc\Simulation tools\kicad_proj\diff-probe\simulation\ltspice\diff_probe_variantA_opa847_parasitics.cir` and `...\diff_probe_variantB_lmh6702_parasitics.cir`. They contain: the populated C network of section 3 (`padc` reduced to 1 fF; the extracted C are added as separate capacitors), 12 branch inductors with 28 K statements (coupling |k| >= 0.05), and the output line `Tout` (55.5 ohm, 0.266 ns); the response is measured at `V(scope)`. Both run with `LTspice.exe -b -Run`; the netlists' own `.meas f3` gives A 752.0 / 566.2 MHz and B 711.6 / 759.3 / 501.4 MHz (rows 0 / 1 / 2), the same as `run_variant_ltspice.py` within 1 MHz (interpolation grid), and the `.raw` / `.log` in the folder belong to these final netlists. Procedure identical to `make_variant_cir.py` (true differential +0.5 / -0.5 V drive, f3 relative to the 2 MHz gain, step 100 mV).

| Variant, row | Case | f3 [MHz] | peaking [dB] (at f) | overshoot [%] | settle [%] | rise 10-90 [ps] | offset K [mV/mA] |
|---|---|---:|---:|---:|---:|---:|---:|
| A, row 0 (R2 = 22 k, optimised OPA847) | assumed 0.15 pF (original) | 508.8 | 0.25 (31) | 10.19 | 1.36 | 950 | 20.61 |
| A, row 0 | **extracted parasitics** | **751.6** | **13.36 (676)** | **23.48** | 23.96 | 874 | 20.61 |
| A, row 1 (R2 = 4.7 k) | assumed 0.15 pF (original) | 463.4 | -0.00 (2) | 7.34 | 1.11 | 950 | 20.91 |
| A, row 1 | **extracted parasitics** | **567.0** | **0.82 (468)** | **15.64** | 3.03 | 873 | 20.91 |
| B, row 0 (LMH6702, R2 = 22 k row) | assumed 0.15 pF (original) | 529.3 | -0.00 (2) | 3.47 | 0.00 | 675 | 20.39 |
| B, row 0 | **extracted parasitics** | **712.0** | **0.34 (339)** | **15.94** | 0.00 | 568 | 20.39 |
| B, row 1 (R2 = 4.7 k) | assumed 0.15 pF (original) | 610.3 | 0.03 (166) | 7.74 | 0.00 | 600 | 20.60 |
| B, row 1 | **extracted parasitics** | **759.3** | **1.59 (447)** | **25.05** | 0.00 | 536 | 20.60 |
| B, row 2 | assumed 0.15 pF (original) | 392.6 | 0.04 (107) | 5.08 | 0.00 | 850 | 50.19 |
| B, row 2 | **extracted parasitics** | **501.5** | **0.69 (229)** | **12.51** | 0.01 | 663 | 50.19 |

Reading: (i) the DC / offset behaviour (K) is unchanged (as expected for fF / nH); (ii) the bandwidth of every design rises by 110 ... 240 MHz and the step overshoot doubles or triples because the assumed 150 fF per place was 2 ... 30 x too large (it was the dominant compensation of the original optimiser); (iii) **A row 0 turns into a 13 dB resonance at 676 MHz** (the OPA847 stage resonance is no longer damped), A row 1 mildly (0.8 dB), B stays flat to within 0.3 ... 1.6 dB. Which result is right for the real board depends on the inductance values (section 5.4); the capacitance part alone (C only, no L, table 5.3) already moves f3 of A by only +4 MHz and of B by +89 MHz, so for A the series inductance of the traces (input, summing node) is the trigger. The OPA847 TINA macromodel near its stage resonance is a "knife edge" (the original README already notes that ngspice disagrees for A) **[?]**.

Figures: `diff-probe\doc\parasitics_figures\parasitics_ac_AB.png` (AC), `parasitics_step_AB.png` (step), `parasitics_places.png`, `parasitics_output_launch.png`.

### 5.3 Which part of the parasitics does it (one group switched on at a time, design row 0)

One group of series inductances switched on at a time on top of the populated C network (`rl_contribution.py`, `work\final_rl_contrib_{A,B}.log`, with the output line):

| Variant A, row 0 | f3 [MHz] | peak [dB] (at f) | overshoot [%] | rise [ps] |
|---|---:|---:|---:|---:|
| assumed 0.15 pF (original) | 508.8 | 0.25 (31) | 10.19 | 950 |
| extracted C only (no L) | 513.1 | 0.32 (31) | 11.47 | 975 |
| + input pads / traces (PAD_P, PAD_N, IN_P, IN_N) | 740.8 | 5.95 (676) | 13.44 | 974 |
| + summing-node traces (U1M, U2M) | 560.0 | 3.31 (692) | 12.18 | 950 |
| + stage-1 output (U1OUT) | 531.6 | 0.45 (676) | 11.79 | 975 |
| + stage-2 output (OUT) | 560.3 | 0.32 (31) | 13.01 | 875 |
| all branches | 751.6 | 13.36 (676) | 23.48 | 874 |

| Variant B, row 0 | f3 [MHz] | peak [dB] (at f) | overshoot [%] | rise [ps] |
|---|---:|---:|---:|---:|
| assumed 0.15 pF (original) | 529.3 | -0.00 (2) | 3.47 | 675 |
| extracted C only (no L) | 618.1 | 0.01 (135) | 9.56 | 625 |
| + input pads / traces | 653.9 | 0.07 (224) | 11.01 | 585 |
| + summing-node traces | 643.2 | 0.06 (219) | 11.90 | 625 |
| + stage-1 output | 608.6 | -0.00 (2) | 8.88 | 625 |
| + stage-2 output | 674.0 | 0.17 (282) | 12.97 | 575 |
| all branches | 712.0 | 0.34 (339) | 15.94 | 568 |

A is triggered by the input-trace and summing-node inductances (the OPA847 stage resonance at 676 MHz); B is only mildly affected by each group. The capacitance change itself (smaller C across the places than assumed) mainly raises the bandwidth of B (+89 MHz), but not of A.

### 5.4 Robustness against the extraction uncertainty (design row 0)

All extracted C x 0.7 / x 1.3, all L x 0.7 / x 1.3, DIS pads floating, with the final line (`param_sensitivity.py`, `work\final_param_sens_{A,B}.log`):

| case | A: f3 [MHz] | A: peak [dB] | A: overshoot [%] | B: f3 [MHz] | B: peak [dB] | B: overshoot [%] |
|---|---:|---:|---:|---:|---:|---:|
| original (0.15 pF) | 508.8 | 0.25 | 10.19 | 529.3 | 0.00 | 3.47 |
| C + L nominal | 751.6 | 13.36 | 23.48 | 712.0 | 0.34 | 15.94 |
| C x 0.7 | 753.3 | 16.53 | 19.55 | 688.8 | 0.18 | 13.67 |
| C x 1.3 | 749.0 | 10.21 | 32.11 | 732.8 | 0.56 | 18.37 |
| L x 0.7 | 745.9 | 15.71 | 15.92 | 683.9 | 0.19 | 13.76 |
| L x 1.3 | 751.0 | 6.86 | 47.05 | 739.1 | 0.54 | 18.28 |
| DIS pads floating | 751.8 | 13.32 | 23.61 | 711.0 | 0.33 | 15.77 |
| C only (L = 0) | 513.1 | 0.32 | 11.47 | 618.1 | 0.01 | 9.56 |
| L only (C = 1 fF) | 753.4 | 10.39 | 15.59 | 629.7 | 0.00 | 9.16 |

Within +-30 % of C or L, A always has a 7 ... 17 dB resonance near 676 MHz and an overshoot 16 ... 47 %; B stays within f3 684 ... 739 MHz, peaking <= 0.56 dB, overshoot 14 ... 18 %. Even a quarter of the Q3D inductance (analytic-L x 0.25 run, earlier netlists) leaves A with 3 dB of peaking **[O]**. Conclusion robust against the extraction uncertainty: **A row 0 is not usable with the real parasitics unless it is re-tuned; B survives with changed bandwidth / overshoot.**

### 5.5 Capacitors to re-tune (one capacitor changed at a time, final netlists; this is not a re-optimisation)

`retune_scan.py` (one value at a time, SPICE names; baseline row 0; `work\final_scan_{A,B}.log`). Original values of row 0: A C4 = 8.2 pF, C1 = C2 = 2.7 pF, C3 = 10 pF, C6 = 2 pF; B C6 = 0.7 pF, C7 = 1.5 pF, C3 = 2.4 pF, C1 = C2 = 0.7 pF.

| Variant | change | f3 [MHz] | peak [dB] (at f) | overshoot [%] | rise [ps] |
|---|---|---:|---:|---:|---:|
| A as is (extracted) | - | 751.6 | 13.36 (676) | 23.48 | 874 |
| A | C4 8.2 -> 6.2 pF | 564.8 | 0.98 (129) | 16.79 | 923 |
| A | C4 8.2 -> 5.6 pF | 530.0 | 1.34 (129) | 18.06 | 920 |
| A | C4 8.2 -> 6.8 pF | 747.8 | 5.01 (692) | 16.64 | 915 |
| A | C1 = C2 2.7 -> 2.0 pF | 524.0 | 0.47 (178) | 16.87 | 948 |
| A | C1 = C2 2.7 -> 2.2 pF | 582.9 | 5.08 (676) | 16.33 | 924 |
| A | C3 10 -> 4.7 pF | 744.6 | 7.08 (661) | 62.24 | 797 |
| A | C6 2.0 -> 1.0 pF | 736.4 | 12.25 (676) | 53.46 | 770 |
| B as is (extracted) | - | 712.0 | 0.34 (339) | 15.94 | 568 |
| B | **C6 0.7 -> 1.8 pF** | **577.0** | **0.00** | **3.91** | 652 |
| B | C6 0.7 -> 2.0 pF | 546.6 | 0.00 | 2.18 | 686 |
| B | C6 0.7 -> 1.5 pF | 618.9 | 0.00 | 6.81 | 627 |
| B | C7 1.5 -> 1.0 pF | 680.6 | 0.14 (275) | 13.51 | 586 |
| B | C3 2.4 -> 1.8 pF | 708.3 | 0.17 (295) | 14.27 | 567 |
| B | C1 = C2 0.7 -> 1.0 pF | 704.2 | 0.29 (324) | 15.32 | 563 |

- **B:** only C6 matters; raising it from 0.7 pF to 1.8 ... 2.0 pF restores the original flat response (f3 547 ... 577 MHz, overshoot 2 ... 4 % against 529 MHz / 3.5 % before). C3, C7, C1 / C2 change < 5 %. (E24 value: 1.8 pF.)
- **A:** the stage-1 feedback capacitor C4 and the input capacitors C1 = C2 are the knobs: **C4 8.2 -> 6.2 pF** (f3 565 MHz, peaking 1.0 dB, 17 % overshoot) or **C1 = C2 2.7 -> 2.0 pF** (f3 524 MHz, 0.5 dB, 17 %). Both have a cliff (C4 6.8 pF, C1 = C2 2.2 pF jump back to a 5 dB resonance), so A has little margin: with part tolerances (+-5 % C0G, board variation) a cliff 10 % away is not robust. Combined moves (C4 and C1 = C2 together) were not scanned **[?]**. Recommendation: build B first, or re-optimise A with the extracted network inside `probe_joint_opt.py` (not done, task asked not to unless cheap).

## 6. Sensitivity of the extracted capacitances (Q3D, reduced window SUM)

Q3D, window SUM, pads only; base = KB-6164 Dk 4.6 without solder mask. dk +-10 % = 4.14 / 5.06; mask = 10 um film, eps 3.3 [?] on all copper; body = populated 0402 (alumina 9.8 [?]); trace +-10 % = all track widths scaled 0.9 / 1.1 (the cases dk, mask and trace were convergence-checked with the solver footnote, only SUM_base and SUM_body have a model-level continuity audit; the geometry is identical for the dk and mask cases, the trace-width cases are not separately audited [?]). Source: `D:\Ansys_proj\diff_probe_sim\parasitics\q3d\SUM_*\C_maxwell_fF.csv`.

| quantity [fF] | base | dk-10% | dk+10% | mask | body | trace-10% | trace+10% |
|---|---:|---:|---:|---:|---:|---:|---:|
| C across R3 | 3.07 | 2.85 (-7.4 %) | 3.32 (+8.1 %) | 2.78 (-9.6 %) | 15.83 (+415.2 %) | 3.08 (+0.2 %) | 3.09 (+0.4 %) |
| C across R4 | 10.19 | 9.43 (-7.4 %) | 10.99 (+7.9 %) | 9.78 (-4.0 %) | 23.91 (+134.8 %) | 9.91 (-2.7 %) | 10.52 (+3.3 %) |
| C across R5 | 43.96 | 40.73 (-7.4 %) | 47.72 (+8.6 %) | 47.23 (+7.4 %) | 73.28 (+66.7 %) | 43.54 (-0.9 %) | 45.20 (+2.8 %) |
| C across R6 | 7.49 | 6.99 (-6.7 %) | 8.04 (+7.3 %) | 7.22 (-3.7 %) | 20.68 (+176.0 %) | 7.28 (-2.9 %) | 7.82 (+4.3 %) |
| C across R7 | 6.47 | 6.02 (-6.9 %) | 6.99 (+8.1 %) | 6.30 (-2.6 %) | 30.94 (+378.0 %) | 6.51 (+0.6 %) | 6.56 (+1.4 %) |
| C in_n to ground | 194.5 | 178.7 (-8.1 %) | 211.5 (+8.7 %) | 204.5 (+5.2 %) | 193.2 (-0.7 %) | 194.3 (-0.1 %) | 196.7 (+1.1 %) |
| C in_p to ground | 222.8 | 204.9 (-8.0 %) | 242.5 (+8.8 %) | 236.0 (+6.0 %) | 222.4 (-0.2 %) | 222.4 (-0.1 %) | 226.2 (+1.6 %) |
| C oprec to ground | 532.0 | 488.5 (-8.2 %) | 579.5 (+8.9 %) | 569.2 (+7.0 %) | 568.4 (+6.9 %) | 530.8 (-0.2 %) | 539.0 (+1.3 %) |
| C out to ground | 711.6 | 656.0 (-7.8 %) | 776.1 (+9.1 %) | 811.0 (+14.0 %) | 753.9 (+5.9 %) | 688.7 (-3.2 %) | 751.2 (+5.6 %) |
| C outpad to ground | 255.9 | 236.1 (-7.7 %) | 278.9 (+9.0 %) | 295.6 (+15.5 %) | 265.8 (+3.9 %) | 246.4 (-3.7 %) | 269.5 (+5.3 %) |
| C u1m to ground | 458.8 | 422.9 (-7.8 %) | 499.8 (+8.9 %) | 507.1 (+10.5 %) | 529.6 (+15.4 %) | 455.0 (-0.8 %) | 469.8 (+2.4 %) |
| C u1out to ground | 321.8 | 296.4 (-7.9 %) | 350.8 (+9.0 %) | 345.3 (+7.3 %) | 360.0 (+11.9 %) | 323.0 (+0.4 %) | 325.7 (+1.2 %) |
| C u2m to ground | 305.3 | 280.4 (-8.2 %) | 333.1 (+9.1 %) | 321.9 (+5.4 %) | 340.9 (+11.7 %) | 305.3 (-0.0 %) | 309.5 (+1.4 %) |

Reading: the laminate Dk (+-10 %) scales all values by +-7 ... 9 %; the solder mask raises the node-to-ground values by 5 ... 15 %; trace widths +-10 % change the node values by <= 6 %. The place values of R3 ... R7 (3 ... 44 fF) therefore stay far below the assumed 150 fF under every variation; the mounted body (+415 % at R3) is the largest single uncertainty, see section 3.1.

## 7. Caveats, what is not verified, open questions

**Not verified / assumptions (all [?] unless stated)**
1. **PCB revision vs hardware.** The PCB file (`kicad\diff-probe.kicad_pcb`, dated 2025-05-21, SHA-256 of the copy `D:\Ansys_proj\diff_probe_sim\parasitics\inputs\diff-probe.kicad_pcb` = 41C81732E2A4D22BC2C27E9912E17BB814747F0E4C342C4EA26A6A94B7D7A56C) is the older "variant B" board; its topology R1 ... R7 matches the SPICE nodes, but the SPICE compensation capacitors sit piggy-backed on the resistor pads, while the PCB's C3 / C4 are tantalum supply capacitors (name clash only). If the OPA847 board was re-laid, repeat the extraction (the whole chain reruns in about 1.5 h, `run_q3d_queue.ps1`).
2. **Material data.** Laminate: KB-6164 datasheet Dk 4.6, Df 0.016 (`D:\Ansys_proj\Mechanical_Hardware_Database\MATERIAL_PARAMETERS_LAMINATES.md`, JLC04161H-3313 summary; the JLCPCB impedance PDF in `doc\` gives core 4.6 and mask 3.8) **[V from datasheet]**, the KiCad stackup says 4.5 (difference covered by the +-10 % runs, section 6). Copper 35 um as in the stackup; conductivity 5.8e7 S/m (library copper). Solder mask 10 um, eps 3.3: assumed **[?]**.
3. **Body of the 0402 parts** (alumina 9.8, 1.0 x 0.5 x 0.35 mm, 0.2 mm end caps): generic EIA 0402 geometry, no datasheet in the knowledge bases for the real parts; populated vs pads-only differ by +13 ... +29 fF per place, so the true value lies between the two columns (or above, if the part has its own capacitance).
4. **IC packages and connectors.** U1 / U2 pad capacitances are the copper pads only; the package capacitance and bond-wire inductance are inside the macromodels (OPA847 TINA / LMH6702) or absent. SMA J4 and the J1 mating connector are not modelled (the output line ends in a 50 ohm port).
5. **L extraction.** Q3D branch inductances (partial L with eddy return in the planes) differ from the analytic microstrip loop L by 1.4 ... 2.1 x; the 8-port HFSS fit cannot discriminate (section 3.3). All A / B conclusions are therefore shown against +-30 % of L; a measurement (VNA of the open nose, TDR of the summing node) would settle it. 
6. **Frequency.** C is quasi-static (solved at 500 MHz, not swept; the HFSS 50 MHz comparison in section 2 is the only cross-frequency evidence), L at 500 MHz (copper R about 0.1 ohm, skin depth 3 um at 500 MHz vs 35 um copper). Dielectric loss (Df 0.016) is not part of the C network **[?]**.
7. **Windows.** AMPNOSE contains the whole amplifier front end but cuts the nets that leave it (OPREC, OUTPAD, rails); node-to-ground values of those truncated nets are lower bounds. SUM_base reports "Bad quality triangles" in the Q3D mesh; its place values nevertheless agree with AMPNOSE (section 2).
8. **SPICE.** LTspice 26.0.2 only; A sits at a knife edge (OPA847 stage resonance) so small solver differences matter; no ngspice cross-check of the parasitics netlists was done.
9. **Open nose only** (nothing attached at J1): the attached DUT / probe tip is not part of this extraction.

**Incidents during this work (recorded in the KB, rows 141 ... 147)**
- The first output model (HFSS out2) used a window that cut the routed output trace; the geometry audit failed, the result (116 ohm line) was withdrawn, out3 is the valid one.
- While cleaning scratch folders I deleted the `.raw` / `.log` result files of the ORIGINAL variants A and B in `simulation\ltspice\` (a `Remove-Item` loop). They are LTspice outputs, not inputs; I regenerated them by re-running the unchanged original netlists (`LTspice.exe -b -Run`): file sizes are identical (12,423,366 and 18,520,968 bytes for the .raw files; logs 1,232 and 1,455 bytes) and the measured values reproduce the repository numbers (A row 0 508.8 MHz / 0.25 dB / 10.19 %; B row 0 529.3 MHz / 3.47 %). The netlists were never touched.
- Orphaned `ansyscl.exe` processes held two HFSS licences after a forced AEDT kill; only my own processes were stopped.

**Open questions for the user**
1. Which PCB revision is the one to be built (the 2025-05-21 file extracted here)? If the OPA847 board differs, send the file.
2. Is the 0402 resistor body model acceptable (datasheet of the real 0402 resistor series would let us replace the alumina assumption)?
3. Should variant A be re-optimised with the extracted network inside `probe_joint_opt.py` (hours of CPU, not cheap), or is variant B the one to build?
4. A measurement of the open nose (VNA, the existing ZNB20 is not used here) would validate the 0.17 pF / 0.27 pF numbers and the L; instrument access needs your approval.

## 8. Files and reproduction

All paths absolute. Project folder `D:\Ansys_proj\diff_probe_sim\parasitics\` (`scripts\`, `tests\`, `q3d\<run>\`, `hfss3d\<run>\`, `edb\`, `work\`, `lt_cases\`, `inputs\`, `results\`). Library copies with MANIFEST (section 5b of AGENTS.md): `D:\Ansys_proj\KnowledgeBase_sim_tools\scripts\library\q3d\diffprobe_parasitics_q3d\` and `D:\Ansys_proj\KnowledgeBase_sim_tools\scripts\library\hfss\diffprobe_parasitics_hfss\`; KB note `D:\Ansys_proj\KnowledgeBase_sim_tools\condensed\24_q3d_hfss_board_parasitics_extraction.md`; KB rows 141 ... 147 and checklist 67 ... 70 in `D:\Ansys_proj\HFSS_Workflow_Knowledge_Base.md`.

Deliverables in this repository: this report; `simulation\ltspice\diff_probe_variantA_opa847_parasitics.cir`; `simulation\ltspice\diff_probe_variantB_lmh6702_parasitics.cir` (plus the `.raw` / `.log` written by the batch runs); `doc\parasitics_figures\*.png`.

**Local vs HPC.** Everything ran locally (12 cores, one AEDT session at a time): longest Q3D run 22 min, longest HFSS run 21 min, all below the 30 min / 30 GB threshold; no HPC job was prepared, staged or submitted, no instrument was touched, nothing was committed.

**Reproduction (cwd `D:\Ansys_proj\diff_probe_sim\parasitics`, Python 3.12, PyAEDT 1.3.0, AEDT 2026.1):**
```
python -B scripts\build_q3d_window.py --window AMPNOSE --tag body --body            # build only (--body: populated 0402; --rl: AC R/L setup; --dk/--df/--mask: sensitivity)
python -B scripts\solve_q3d.py q3d\AMPNOSE_body\AMPNOSE_body.aedt                   # solves, exports C_maxwell_fF.csv, convergence_evidence.txt (add --rl for the R/L run)
python -B scripts\continuity_audit.py --window AMPNOSE --project q3d\AMPNOSE_body\AMPNOSE_body.aedt --cmat q3d\AMPNOSE_body\C_maxwell_fF.csv --out q3d\AMPNOSE_body\continuity_audit.json
python -B scripts\extract_lumped.py --cmat q3d\AMPNOSE_body\C_maxwell_fF.csv --out work\lumped_body_tied.json
python -B scripts\build_hfss3d.py --edb edb\AMPNOSE_b1.aedb --tag nose8 --ports "<PORT=REF.PAD,...>" --solve   # see header for the port list
python -B scripts\make_parasitics_cir.py --in <original .cir> --lumped work\lumped_body_tied.json --rl-matrix q3d\AMPNOSE_rl\RL_matrix.csv --tline 55.5030971615023 0.266180099645679 2.26259568915381E-15 7.09251835194979E-16 --out <new .cir>
python -B scripts\run_variant_ltspice.py --cir <new .cir> --design 0
python -B -m pytest -q -p no:cacheprovider tests\test_extraction_tools.py             # 6 passed
```
Exact argument lists and the model parameters are in the header of each script (section 5a) and in `work\queue.log`.

