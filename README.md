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
