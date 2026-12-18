What is different in this fork?
===============================
* KiCAD version of only the tested B variant
* Board slightly optimized (NF resistors removed)
* JLCPCB production files added (with assembly)

What is different in this fork?
===============================
* KiCAD version of only the tested B variant
* Board slightly optimized (NF resistors removed)
* JLCPCB production files added (with assembly)

Branch `Autoprobe_interface` (current state)
============================================

* **Amplifiers:** the differential probe project (`kicad/`) is now based on **two OPA847
  amplifiers (about 3.9&nbsp;GHz bandwidth)** with a brought-out **offset voltage**. The
  previous project on `master` used **three LMH6702 amplifiers (about 1.7&nbsp;GHz
  bandwidth)**; the old KiCad files and the upstream description below refer to that variant.
  The OPA847 is supplied from 5&nbsp;V (see the note in the schematic).
* **AutoProbe interface PCB** (`Autoprobe/autoprobe/`): a KiCad 9 board that connects the probe
  to the Keysight/Agilent AutoProbe socket of an oscilloscope (EEPROM data, offset). Fabrication
  files are in `Autoprobe/autoprobe/production/`; EEPROM dumps and notes are in
  `Autoprobe/memory/`.
* **3D-printed plug enclosure for the AutoProbe PCB** (`Autoprobe/autoprobe/cad/enclosure_v05/`,
  version 0.5 is the target version): plug housing, body, reinforced lever, PCB retaining pin,
  soldering fixture for the needle pitch and a snap-in cable bush for two cables (RF lead and the
  4-wire power cable). It is built by a parametric Python script with assembly-sequence sweeps,
  a thin-feature check and a headless Bambu Studio slice; `bambu/AutoProbe_v05_H2D_PETG.3mf`
  is a ready-to-print two-plate project for a Bambu Lab H2D in PETG. See
  [the enclosure README](Autoprobe/autoprobe/cad/enclosure_v05/README.md), the BOM files there,
  and [ENCLOSURE_REQUIREMENTS.md](Autoprobe/autoprobe/cad/ENCLOSURE_REQUIREMENTS.md).
  **Status: nothing has been printed yet**; fits and strengths are hand calculations and slicer
  results, to be verified with the first prints (fit coupon, two bushes, lever).
* Reference material for the enclosure style (Keysight 1152A) is in
  `Autoprobe/autoprobe/cad/reference_1152A/`.

OPA847 variant: component values for a flat response (simulation only)
=====================================================================

The OPA847 is a decompensated amplifier (stable from a noise gain of about 12), but this
differential circuit runs both stages at a noise gain of about 2. With the values as drawn
(R1 = R2 = 100, R3..R6 = 1k, R7 = 49.9) the simulated response peaks (+12.7 dB in ngspice,
+22 dB in LTspice) and the step response rings. Using only the existing resistor pads
(a capacitor may be soldered across a resistor, "two parts in one place"), an optimizer found
the following set (LTspice-based optimisation with a Monte Carlo robustness ranking, rounded to
E96 resistors and C0G E24 capacitors, 0402). Full list with quantities:
[doc/BOM_OPA847_optimal_RC.csv](doc/BOM_OPA847_optimal_RC.csv).

| Ref | Original | Optimal | Capacitor across the resistor |
|---|---|---|---|
| R1, R2 (input series) | 100 | **348 ohm** | **3.9 pF** |
| R3 (U1 input resistor) | 1k | **348 ohm** | **4.7 pF** |
| R4 (U1 feedback) | 1k | **178 ohm** | **3.6 pF** |
| R5 (U2 input resistor) | 1k | **348 ohm** | none |
| R6 (U2 feedback) | 1k | **604 ohm** | **1.6 pF** |
| R7 (output series) | 49.9 | **95.3 ohm** | **1.0 pF** |

Simulation results (matched 50 ohm scope input, gain 0 dB at 2 MHz, 0.15 pF pad capacitance
assumed across every place [?]):

| Simulator | Parts | -3 dB | Peaking | Step overshoot |
|---|---|---|---|---|
| LTspice 26 | as drawn | 437 MHz | +23 dB at 229 MHz | 99-300 % (rings) |
| LTspice 26 | **optimal set above** | **724 MHz** (Monte Carlo 676 / 719 / 757 MHz, 5/50/95 %, R 1 %, C +-0.25 pF; 706-738 MHz with C +-0.1 pF) | 0.24 dB (worst 1.8 dB, resp. 0.9 dB) | 0 % |
| ngspice-46 | as drawn | 300 MHz | +12.7 dB | 510 % |
| ngspice-46 | optimal set above | 541-584 MHz | 1.9-2.8 dB | 8.6 % |

The gain at 2 MHz of the optimal set is -0.53 dB (output series resistor 95.3 ohm into 50 ohm).
An earlier set found with ngspice (R3 = R5 = 240, R4 = 124, R6 = 464, R7 = 97.6, C 3.0 / 6.2 / 2.4 pF)
gave 541 MHz in ngspice but only about 200 MHz in LTspice; it was replaced.

**Caution:** the two simulators agree on the operating point (24.1 mV and 26.6 mV output
offset) but not on the small-signal response of the same TI OPA847 model (also for a plain
gain of +12 stage: peaking 5.3 dB in ngspice, 2.9 dB in LTspice; the datasheet gives about
600 MHz). The set is therefore **not measured and only partly confirmed** (both simulators give
a usable, flat-ish response with it, but the numbers differ by 25 %); order spare capacitor values
for tuning and measure the response before relying on it. The OPA847 remains a poor choice for
this circuit; the LMH6702 (SOT-23-5, same footprint) with R3..R6 = 237 ohm gave 502 MHz flat in
ngspice ([doc/OPAMP_REPLACEMENT_NOTES.md](doc/OPAMP_REPLACEMENT_NOTES.md)), not yet cross-checked in
LTspice. R3 is also the series resistor of the offset network: with the new R3 the offset input
is about 4 times less sensitive (0.79 mV of output per V on the AutoProbe offset pin instead
of 2.51 mV, ngspice) and the DC gain is affected by the source impedance of the offset
network, see the offset section / `doc/OFFSET_DESIGN.md`.
LTspice netlists and the schematic (AC, step response and `diff_probe_opa847.asc`, parameter
`opt` = 0 as drawn / 1 earlier ngspice set / 2 final set): [simulation/ltspice/](simulation/ltspice/).

An almost GHZ active differential probe
=======================================

(Upstream description of the original design, LMH6702 variant.)

This is the design for an active differential probe which has a
bandwidth of about 800MHz and which is useful to beyond 1GHz.

I have written some articles about the probe:
[Part&nbsp;1](http://blog.weinigel.se/2016/02/26/ghz-differential-probe.html),
[Part&nbsp;2](http://blog.weinigel.se/2016/02/28/ghz-differential-probe-2.html), and
[Part&nbsp;3](http://blog.weinigel.se/2016/03/16/ghz-differential-probe-3.html).

A few notes
===========

So far I have only built the B variant of the probe, that is, the
probe with separate OP amps for the inputs.

On variant B, the input resistors R20/R21, R28/R29 and output
resistors R30/R31 are arranged in such a way that one can use just one
resistor between the input of the first resistor to the output of the
second resistor.  That's why it says "0Ω/NF" on one of the resistors
in both pairs.

The image in [S21ProbeBW_1.png](S21ProbeBW_1.png) shows a plot of the
frequency response for variant B using LMH6702 OP-AMPs, 150Ω on R20
and R28, 220Ω on R26, R27, R37 and R38 and 1.1k on R22 and R32.  Note
that the 150Ω resistors were mounted across R20/R21 and R28/R29 and
the and 50Ω matching resistor for the output was mounted across
R30/R31.  The power supply with a LMH6702 OP-AMPs should be about 5V
and the probe should be able to measure signals up to about +/-3.3V.

If you want the probe input to be AC coupled you can mount the input
resistor in its proper position on R20 and R28 and mount a capacitor
(0.1µF might be a good starting value) on R21 and R29.  You can also
AC couple the output by mounting the 50Ω matching resistor on R30 and
a another small capacitor on R31.

License
=======

[diff-probe](https://github.com/wingel/diff-probe) by
[Christer Weinigel](mailto:christer@weinigel.se) is licensed under a
[Creative Commons Attribution 4.0 International
License](http://creativecommons.org/licenses/by/4.0/).

![CC BY](https://i.creativecommons.org/l/by/4.0/88x31.png)

The intent is to make this PCB available to anyone that finds it
useful as long as I get credit for the original design.  If you want
to use the design and have issues with the above license, please
contact me.
