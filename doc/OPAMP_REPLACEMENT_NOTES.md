# Drop-in op-amp replacements for the diff-probe PCB (OPA847 footprint)

Date: 2026-12-18. Evidence labels: [V] verified from a datasheet or simulation, [O] observed, [?] not verified.

## Conclusion

**LMH6702 (TI, SOT-23-5) is the only sensible drop-in replacement** for the OPA847 on the existing PCB
(no PCB change, only component values). OPA690 is a lower-bandwidth fallback.
All amplifiers with a very high gain-bandwidth product (OPA847, LMH6629, LMH6624, ADA4895-1, LT6230-10, OPA855)
are decompensated (minimum stable gain 10 to 12) and cannot work in this topology.

## Why

- Each stage of the balanced difference amplifier has a noise gain of about 2. For a balanced stage a*b = 1
  (a = R4/R3, b = R6/R5), so the noise gains (1+a) and (1+b) can never both be >= 12.
- OPA847 as drawn: -3 dB about 300 MHz into 50 ohm, +12.7 dB peaking at 150 MHz, step overshoot 510 %,
  no combination of R / R||C values gives a flat response [V simulated, `D:\Ansys_proj\diff_probe_sim\README.md`].
- The 3.9 GHz of the OPA847 is a gain-bandwidth product, not a usable closed-loop bandwidth at gain 2.

## Footprint

PCB footprint: `Package_TO_SOT_SMD:SOT-23-6`, pins: 1 OUT, 2 V-, 3 +IN, 4 -IN, 5 DIS, 6 V+ [V, OPA847 symbol and datasheet].
A SOT-23-5 package has no middle pin on one side; its pin 5 (V+) lands on pad 6 of the SOT-23-6 footprint, pad 5 (DIS) stays empty.

## Candidates

| Part | Maker | Bandwidth (datasheet) | Pin-compatible | Minimum stable gain | Verdict |
|---|---|---|---|---|---|
| **LMH6702** (DBV, SOT-23-5) | TI | 1.7 GHz (G = +2, RL = 100 ohm) | yes [V] (DBV: 1 OUT, 2 V-, 3 +IN, 4 -IN, 5 V+) | 1 | **Use.** Simulated: R3..R6 = 1 k -> 145 MHz flat; 500 / 237 / 100 ohm -> 289 / 502 / 726 MHz flat, no peaking |
| OPA690 (DBV, SOT-23-6) | TI | 535 MHz (G = +1) | yes [V] (same 6 pins incl. DIS) | 1 | Fallback, simple swap; expected ~300 MHz flat [?, not simulated]; supply 5..12 V |
| OPA695 (DBV, SOT-23-6) | TI | 1.9 GHz (G = +1), 600 MHz (G = +8) | yes [V] (same 6 pins incl. DIS) | current-feedback | Needs new R3..R6 (feedback resistor sets bandwidth and stability); topology suitability unknown [?] |
| LMH6629 (DBV, SOT-23-5) | TI | 4 GHz GBW, 900 MHz at G = 10 | pins yes [V] | 10 (SOT-23-5 fixed) | No: same problem as OPA847 |
| LMH6624 (DBV, SOT-23-5) | TI | 1.5 GHz GBW | pins yes [V] | 10 | No |
| OPA855 / OPA856 | TI | 8 GHz / 1.1 GHz GBW | no [V] (WSON-8 DSG only) | 7 / 1 | No (package) |
| ADA4895-1 (SOT-23-6) | ADI | > 1.5 GHz GBW | pin order OUT, -VS, +IN, -IN, DISABLE, +VS from the datasheet snippet [?] | 10 | No |
| ADA4807-1 (SOT-23-6) | ADI | 200 MHz | not checked [?] | 1 | No (too slow) |
| LT6230-10 (TSOT-23-6) | ADI | 1.45 GHz GBW | not checked [?] | 10 | No (the schematic text box already mentions LT6230CS6) |

No ADI part was found in SOT-23-6 that has both a bandwidth above 1 GHz and low-gain stability [?: searched via analog.com summaries only].

## Rework to do for the LMH6702 variant

- Set R3..R6 to 237 ohm (502 MHz flat) or 100 ohm (726 MHz flat); check output loading of the first stage and the 49.9 ohm output resistor.
- Recompute the offset divider R9 99 k / R10 1 k, because R3 ties the inverting node to it (smaller R3..R6 change the offset scaling).
- The LMH6702 has no disable pin: leave pad 5 unpopulated; check that nothing on the net at pad 5 is driven to a supply.
- LMH6702 SOT-23-5 supply: +-5 V typical [?: verify the maximum supply against the interface rails before assembly].
- Re-run `probe_bw_lmh6702.py` with the final values and tolerances; the model is a typical-curve model without layout parasitics.

## Update 2026-12-18 (late): LTspice with true differential drive

The earlier numbers (including "502 MHz flat" in ngspice) used a single-ended drive (signal on IN_P only). With a true differential drive in LTspice (pad_p +0.5 V, pad_n -0.5 V, 0.15 pF pad capacitance, matched 50 ohm, offset network R9 4.64 k / R10 75 ohm, C13 not fitted; script `D:\Ansys_proj\diff_probe_sim\probe_opa847_ltspice_diff.py` and the LMH6702 evaluation in its addendum):

| Part | Result (true differential drive) |
|---|---|
| OPA847 (any R||C set) | robust optimum only about 130 MHz (Monte Carlo 99-134 MHz); the 743 MHz continuous optimum is fragile (every E96/E24 neighbour < 300 MHz); the single-ended sets (R3 = 348 ...) are not valid |
| **LMH6702**, R3 = 76.8 (+ 73.8 ohm offset node), R4 = R5 = R6 = 150, R1 = R2 = 100, R7 = 49.9, no capacitors | **-3 dB 469 MHz, no peaking, overshoot 4.7 %, gain -0.03 dB, a*b = 0.996** |
| LMH6702, effective R = 120 / 200 ohm | 526 MHz (6.5 % overshoot) / 392 MHz (2.2 %) |

Update 2026-12-23: both variants are kept; use the joint designs (signal path + offset network) of `BOM_VARIANT_A_OPA847.csv` (OPA847) and `BOM_VARIANT_B_LMH6702.csv` (LMH6702: 529 / 610 MHz, identical in ngspice and LTspice); the earlier `BOM_LMH6702_swap.csv` is archived in `D:\Ansys_proj\_ARCHIVE\2026-12-23_superseded_by_variant_boms\`. [LTspice and ngspice for LMH6702; not measured.]

## Sources

- TI datasheets (downloaded 2026-12-18): OPA847 SBOS251E, OPA690 SBOS223I, OPA695 SBOS293J, LMH6702 SNOSA03H, LMH6624/6626 SNOSA42G, LMH6629 SNOSB18I, OPA855 SBOS622D, OPA856 SBOS623.
- ADI product pages: ADA4895-1, ADA4807-1, LT6230 (summaries only).
- Simulations: `D:\Ansys_proj\diff_probe_sim\README.md` and the library copy
  `D:\Ansys_proj\KnowledgeBase_sim_tools\scripts\library\spice\diff_probe_opa847_bw\`.
