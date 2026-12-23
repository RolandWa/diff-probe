# AutoProbe interface, offset voltage, scopes and probes - project notes

Date: 2026-12-18. Evidence labels: [V] verified from a primary source or simulation, [O] observed in project files or on a web page, [?] not verified.
Project: `diff-probe` (AutoProbe interface board `Autoprobe\autoprobe\autoprobe.kicad_sch` + 2 x OPA847 differential probe `kicad\diff-probe.kicad_sch`).

## 1. Interface pinout (AutoProbe I, 9 pins under the BNC)

| Pin | Function | Source |
|---|---|---|
| 1 | +3 ... +6 V probe supply, value selected by Rs on pin 7 | EEVblog thread (`Autoprobe\Agilent probe interface ( AutoProbe and Probe Id) - Page 1.pdf`) [O]; hardwarebook.info agrees [O] |
| 2 | -3 ... -6 V probe supply | same |
| 3 | **OFFSET: a current of -1 ... +1 mA, voltage limited to +-6 V** | same; patent US 5,939,875 [V] |
| 4 / 6 | SDA / SCL, I2C EEPROM 24C02 at 0xA2 (smart probes) | EEVblog [O] |
| 5 | probe ID resistor to GND (scope divider 28.7 k / 178 k from 5 V); 46.4 k = smart probe, EEPROM is read | EEVblog [O] |
| 7 | Rs resistor to GND selects the supply voltage (10 k = 5 V on the user's board) | EEVblog [O] |
| 8 / 9 | -12 V / +12 V (about 200 mA total) | EEVblog [O] |

The 3000 X-series interface is a cost-reduced version with a fixed +-5 V supply instead of the variable 3..6 V rail [O, EEVblog].
Keysight lists AutoProbe as providing probe power, probe offset and automatic probe type / attenuation configuration (`https://prc.keysight.com/Content/ProbeInterfaces.html`) [V].

## 2. How the offset works (answer to "did I understand it correctly")

Yes: the offset is **a current, not a voltage**. [V, patent US 5,939,875, `Autoprobe\US5939875.pdf`, section "Offset Capability"]

- A DAC-controlled current source in the scope drives the OFFSET line (pin 3) with +-1 mA (tolerance +-0.01 mA, preferred in the patent).
- The probe pod contains a resistor to probe common that converts the current to a voltage; the patent's preferred value is about **5 kOhm**, with a capacitor in parallel for filtering / ESD, giving +-5 V; the offset voltage is limited to +-6 V (compliance of the source about +-5 V).
- The current generator is calibrated to zero current independent of the probe (comparator + binary search of the PROG DAC), so offset errors come from the probe resistor, not from the scope.
- The probe's own circuit applies that voltage to shift the signal; the scope learns the conversion from the probe ID / EEPROM (default offset and gain floats at EEPROM 0x53 and 0x57 for newer probes, 0x40 and 0x44 for older ones, MSO6034A firmware analysis in the EEVblog thread) [O].
- The patent text contains one inconsistency: a table says "0 to +1 mA" while the main text says +-1 mA [V, noted].
- Offset range at the probe tip is set by the probe, not by the interface: 1130A / 1131A +-12 V (single-ended probing), 1152A +-20 V, N2795A +-8 V, N2796A / N2797A +-12 V [V, Keysight pages]. A +-6 V pin voltage is therefore scaled by the probe (gain of about 1.3 to 3.3).

### 2.1 How this is built in the project

- AutoProbe interface board [O, netlist of `autoprobe.kicad_sch`]: pin 3 net `Offset` -> J3 pin 4 (cable to the diff-probe) and **R2 = 22 kOhm to GND, C1 = 100 nF to GND** in the schematic. **Discrepancy [O]:** `autoprobe.kicad_pcb`, `autoprobe.net` and both BOMs (`production\bom.csv`, `jlcpcb\production_files\BOM-autoprobe.csv`) still list **R2 = 4k7**; the schematic was changed to 22k without updating the PCB / BOM, so the soldered value is not known (check the board). Pin 5 -> R1 46.4 k, pin 7 -> R3 10 k (smart probe ID, 5 V supply).
- Consequence of R2 = 22 kOhm: V = I x 22 k reaches the +-5 ... 6 V limit already at |I| of about 0.23 to 0.27 mA, i.e. only the inner quarter of the scope's +-1 mA range is usable; larger scope offsets are clipped. With the patent's 5 kOhm the full +-1 mA range would map to +-5 V [calculated]. Whether the scope assumes a different resistor for the emulated probe ID (and so mis-scales the displayed offset by up to 22 k / 5 k = 4.4x) is not known [?].
- diff-probe board [O, netlist of `diff-probe.kicad_sch`]: net `/offset` (J3 pin 4, C16 100 nF) -> R9 99 k -> `/offset_prec` (R10 1 k to GND, C13 1 nF) -> R3 1 k -> inverting node of U1. So the pin voltage is divided by 100 and added to the first stage.
- Simulated DC transfer (`D:\Ansys_proj\diff_probe_sim\probe_offset_dc.py`, ngspice-46, OPA847 model, matched 50 ohm load, differential input 0 V) [V simulated]:

| V(offset) on pin 3 | V(OutPad) |
|---|---|
| -6 V | +9.0 mV |
| -5 V | +11.5 mV |
| 0 V | +24.1 mV |
| +5 V | +36.7 mV |
| +6 V | +39.2 mV |

Slope = **+2.51 mV of output per V on pin 3**, so the full +-6 V gives only about **+-15 mV** at the output (input-referred about +-15 mV because the probe gain at the scope is 1). The 24 mV at 0 V is the DC offset of the unbalanced circuit (bias currents x 1 k networks; OPA847 input bias is in the 10 uA range [?]). This matches the use of the input as a fine **offset trim**, not as a wide offset like the commercial probes (+-8 ... +-20 V at the tip). If a wide offset is wanted, the 1:100 divider (R9 / R10) and the gain from `/offset_prec` to the output need to be changed (design decision, not done). The full analysis (the offset also changes the DC gain of the probe; the part values that fix it) is in `doc\OFFSET_DESIGN.md`.

### 2.2 KEY FACT: the offset pin is a current source, so the offset range is set by the resistor on the pin

The scope sources **I = -1 ... +1 mA**; what the probe sees is **V(pin) = I x R_pin**, limited to **+-6 V** (compliance about +-5 V). Therefore:

| R from pin 3 to probe common | V(pin) at +-1 mA | usable current range | remark |
|---|---|---|---|
| 5 kOhm (patent, preferred) | +-5 V | full +-1 mA | linear over the whole range; 4.7 kOhm (the value in the JLCPCB BOM of the interface board) gives +-4.7 V |
| 22 kOhm (current schematic of the interface board) | +-6 V limit already at +-0.27 mA | inner 27 % only | the scope's DAC runs into compliance for larger offsets, the offset is clipped |
| lower R (e.g. 1 kOhm) | +-1 V | full +-1 mA | smaller voltage but finer resolution (1 V per mA, 0.015 uA DAC step = 15 uV) |

The probe then scales the pin voltage to the quoted tip offset. Worked examples from verified data [V] (offset and dynamic range are datasheet values; "gain" = tip offset / 6 V pin limit, in brackets with 5 V = 1 mA x 5 kOhm):

| Probe | dynamic range | offset range at the tip | offset / dynamic range | gain inside the probe (pin V -> tip V) | source |
|---|---|---|---|---|---|
| N2795A | +-8 V | +-8 V | 1.0 x | 1.33 (1.6) | Keysight datasheet 5990-6480 |
| N2796A / N2797A | +-8 V | +-12 V | 1.5 x | 2.0 (2.4) | 5990-6480 |
| 1130A / 1131A (InfiniiMax I amp, single-ended probing) | +-2.5 V | +-12 V | 4.8 x | 2.0 (2.4) | Keysight 1130A product page |
| 1152A | +-5 V | +-20 V | 4.0 x | 3.3 (4.0) | 1152A user guide (9018-40052) |
| 1156A / 1157A / 1158A | 5 Vpp (+-2.5 V) | +-15 V | 6 x | 2.5 (3.0) | Keysight 1156/7/8A datasheet |
| N2818A / N2819A (**differential**, 1 M / 200 k, 10:1) | +-20 V / +-15 V | **-95 ... +95 mV / -20 ... +20 mV** | 0.005 x / 0.001 x | trim only | N2818A/N2819A datasheet 5990-4753 |

Example (1130A): 1 mA x 5 kOhm = 5 V on the pin; the probe applies about 2.4 x, so the full scope range gives +-12 V at the tip; with the pin voltage limited to +-6 V the gain is 2.0. Single-ended probes thus offer 1x ... 6x their dynamic range, but **differential active probes (N2818A / N2819A) only have a small offset trim of +-95 mV / +-20 mV**, which is what the diff-probe can realistically offer as well (current source of 1 mA acting on a low-impedance summing node, see `doc\OFFSET_DESIGN.md`). The coordinator's rule of thumb "offset range = 1x to 5x dynamic range" holds for the single-ended probes; for the 1152A the data give 4.0x, not 2.4x.

**What the scope believes [O/?].** The patent (US 5,939,875) says the equipment looks up the probe's operational characteristics (attenuation, offset gain ...) in a table by probe identity and programs the offset DAC from it. A community test (`Hacking Keysight Autoprobe EEPROMs.pdf`) found that at plug-in only the type string and the serial number are read, so the offset scaling comes from the scope's internal probe database (changing the type to N2796A was accepted); firmware analysis of an MSO6034A (EEVblog) says the calibration code also reads two floats from the EEPROM. The scope does **not** measure the offset resistor, so R_pin is invisible to it: the displayed offset equals the real offset only if (real tip offset per mA) = (offset range of the emulated type per mA). The interface board's EEPROM content (which dump was programmed) is not recorded in the project files [?].

**EEPROM floats decoded** (`D:\Ansys_proj\diff_probe_sim\eeprom_offset_floats.py`, big-endian IEEE-754; report `eeprom_offset_floats_report.txt`):

- N2818A and N2819A dumps contain the float pairs **+-0.095 and +-0.02** (at 0x37 / 0x3B and 0x36 / 0x3A) = exactly the datasheet offset adjustment range (-95 ... +95 mV, -20 ... +20 mV) [V by match]; also +-20 / +-60 (N2818A) and +-15 / +-30 (N2819A) at 0x27 / 0x26 and 0x2F / 0x2E (dynamic range and probably maximum input, [?] for the second pair) and 0.1 (attenuation 10:1) at 0x4F / 0x4E.
- N2795A dumps (two units): +-8 at 0x27 and again +-8 at 0x37 = dynamic range +-8 V and offset range +-8 V [V by match to the datasheet].
- 1156A / 1158A dumps: 0x28 = 5.0 (5 Vpp dynamic range), 0x22 = 100000 (100 kOhm input), 0x3C = 10.0 (10:1) and the pair **+-1.5 at 0x30 / 0x34** (= +-15 V offset / 10, [?] interpretation); the old-layout floats at **0x40 = 0.0 and 0x44 = 0.5** are the "default offset and gain" of the EEVblog analysis [?]. 1158A.bin and the N2818A / N2819A / N2795A dumps have **0.0** at 0x53 (default offset 0 V); at 0x57 the 1156A dump has 0.71, the N2795A 0.704 (identical in two units, so a type constant, not a per-unit calibration) and the 1169A 0.171; for 1158A.bin it is 0 [?: meaning unknown, gain-like].
- Consequence: the EEPROM / type carries an **offset range** (the number the scope needs to scale the DAC current). Choose the emulated type whose offset range equals the real offset of the diff-probe per mA (`doc\OFFSET_DESIGN.md`, section 8).

### 2.3 Result of the offset design study (2026-12-18, simulation only, details in `doc\OFFSET_DESIGN.md`)

- The offset network as drawn (R9 99 k / R10 1 k / C13 1 n / C16 100 n) makes the DC gain of the diff-probe **11 ... 12 % lower than the HF gain** (R3 is also the gain resistor of stage 1; ngspice and LTspice agree) and gives only +-4 ... +-14 mV of offset. The offset is limited to K_max = R4 b / (1 + b) = 113 mV per mA (final flat-bandwidth set L) because the 1 mA enters the summing node of U1 whose feedback resistor is R4 = 178 ohm.
- Recommended (no PCB change; superseded 2026-12-23 by the joint variant designs): the offset networks now come together with the signal-path values per variant, e.g. Variant B (LMH6702) 22 k row: R3 127, R9 2.55 k, R10 63.4, **C13 not fitted**; AutoProbe R2 22 k / C1 100 n unchanged: offset +-20.4 mV (the offset adjustment of the Keysight N2819A), DC gain error 0.13 %, |V(pin)| 2.3 V; emulate the **N2819A** EEPROM image so the displayed offset can match [?]. BOMs: `doc\BOM_VARIANT_A_OPA847.csv`, `doc\BOM_VARIANT_B_LMH6702.csv`.
- The interface board carries R2 = 22k in the schematic but 4k7 in the PCB / BOM [O]; with 4k7 use R9 4.32 k, R10 121, R3 232.

## 3. Oscilloscopes with this interface

| Interface | Connector | Scopes (Keysight) | Max bandwidth |
|---|---|---|---|
| AutoProbe I | BNC / precision BNC, 9 pins | Infiniium S-Series, MXR, EXR, InfiniiVision 3000 / 4000 / 6000 X (some), Infiniium 90000A [?] | **8 GHz (Infiniium S-Series)** [V]; MXR / EXR 6 GHz [V] |
| AutoProbe II | 3.5 mm | UXR / 90000 Q, V, X, Z series; InfiniiMax probes of about 10 GHz and more | 33 ... 63 GHz class [?] |
| AutoProbe III | 1.85 mm / 1 mm | UXR series | 110 GHz class [?] |

- The highest-bandwidth scope that carries the **AutoProbe I** interface (the same 9-pin connector as the user's board) is the **Infiniium S-Series, 8 GHz** (precision BNC; 6 and 8 GHz models only with two channels active, 4 GHz with four) [V, datasheet]. EXR / MXR: 6 GHz on all channels [V].
- The Keysight interface page also lists the Infiniium 90000A as an AutoProbe I scope [O]; its bandwidth class (2.5 to 13 GHz) uses a different channel connector, so I treat the 13 GHz figure as [?] for the AutoProbe I connector.
- Adapters between versions exist (for example N5442A for AutoProbe I probes on higher interfaces) [O].

## 4. Probes with the AutoProbe interface

Source: Keysight probe resource center "S-Series Compatible Probes" and "EXR-Series Compatible Probes" pages (`https://prc.keysight.com/Content/Browse%20by%20Scope/s_series.html`, `.../EXR_series.html`) and Keysight product pages, fetched 2026-12-18 [O]. A model without a "discontinued" / "obsolete" label on those pages is listed as **currently sold** [O, not checked individually on the product page].

### 4.1 Currently listed (no discontinued label)

| Model | Type | Bandwidth | Input / range | Offset (if known) |
|---|---|---|---|---|
| N2830A / N2831A / N2832A | InfiniiMax III+ (InfiniiMode) | 4 / 8 / 13 GHz | 1 kOhm differential, +-1.25 V or +-2.5 V | |
| N2750A / N2751A / N2752A | InfiniiMode active differential | 1.5 / 3.5 / 6 GHz | 200 kOhm, 700 fF, +-1 V (2:1), +-5 V (10:1) | |
| 1168B / 1169B | InfiniiMax II | 10 / 12 GHz | 50 kOhm, +-1.65 V | |
| 1130B / 1131B / 1132B / 1134B | InfiniiMax I | 1.5 / 3.5 / 5 / 7 GHz | 50 kOhm, +-2.5 V | +-12 V (1130A/1131A data) |
| N7024A | single-ended power rail | 6 GHz | 50 kOhm, +-0.6 V | |
| N7020A | single-ended power rail | 2 GHz | +-850 mV | |
| N2797A | single-ended, extreme temperature | 1.5 GHz | 1 MOhm, 1 pF, +-8 V | |
| N2796A / N2795A | single-ended active | 2 / 1 GHz | 1 MOhm, 1 pF, +-8 V | +-12 V / +-8 V |
| N2818A / N2819A | active differential | 200 / 800 MHz | 1 MOhm 3.5 pF / 200 kOhm 1 pF, +-20 / +-15 V | |
| DP0010A / 11A / 12A / 13A | mid-voltage differential | 250 MHz / 500 MHz / 1 GHz / 1.7 GHz | +-8.4 V / +-42 V | |
| DP0001A | high-voltage differential | 400 MHz | up to +-2000 V | |
| N2790A | high-voltage differential | 100 MHz | +-1400 V | |
| N2804A / N2805A | high-voltage | 300 / 200 MHz | +-300 V / +-100 V (with N5442A adapter) | |
| N7026A | current | 150 MHz | up to 30 A | |
| N2820A / N2821A | high-sensitivity current | 3 MHz | 50 uA ... 5 A | |
| N2893A | current | 100 MHz | 15 A rms | |
| 1147B | current | 50 MHz | 15 A peak | |

Note: the Keysight product page for **N2819A** carries "Discontinued / Currently supported" while the S-Series table still lists it [O, conflict]. DP0030A has BNC + USB, DP0031A / 32A / 33A use AutoProbe I (3000 X page) [O].

### 4.2 Discontinued / obsolete (labelled on Keysight pages)

| Model | Type | Bandwidth | Status |
|---|---|---|---|
| 1157A | single-ended active | 2.5 GHz, 100 kOhm, 0.8 pF | Discontinued [V] |
| 1158A | single-ended active | 4 GHz, 100 kOhm, 0.8 pF | Discontinued [V] |
| 1147A | current | 50 MHz, 0.1 V/A | Discontinued [V] |
| 1152A | single-ended active | 2.5 GHz, 100 kOhm, 0.6 pF, +-5 V, offset +-20 V | Obsolete [V] |
| 1130A / 1131A / 1132A / 1134A | InfiniiMax I amplifiers | 1.5 / 3.5 / 5 / 7 GHz | Obsolete [V for 1130A, 1131A], replaced by the B versions |
| N2819A | differential | 800 MHz | Discontinued / currently supported [V] |
| 1156A | single-ended active | 1.5 GHz | in scope firmware model list [O], status [?] |
| 1153A, 1154A, 1155A, 1159A | older HP / Agilent active probes | | named in project notes [?], not verified on a Keysight page |

The 3000 X firmware (analysed in `Autoprobe\probe_models.png`, MSO6034A / Ghidra) has a model list that includes 1158A, 1157A, 1156A, 1130A, 1131A, 1132A, 1133A, 1134A, N2795A, N2796A, N2893A and more [O].

### 4.3 Not AutoProbe (BNC / SMA only), do not buy for this interface

N2791A, N2792A, N2793A (BNC differential, same electronics as N2818A / N2819A), N2891A, N7040A / 41A / 42A, N2780B-N2783B, 1146A / B, passive probes N2870A-N2876A, PP0001A-3A. [O, S-Series page]

## 4a. Case study: 1152A smart-probe mod board (EEVblog thread + circuitvalley blog, May 2023)

Source: EEVblog "Agilent 1152A Active Probe Auto Probe Interface Mod Board" (`https://www.eevblog.com/forum/testgear/agilent-1152a-active-probe-auto-probe-interface-mod-board/`, topic starter RoadRunner = Gaurav Singh), blog post `https://www.circuitvalley.com/2023/05/agilent-keysight-1152a-active-probe-smart-probe-eeprom-.html`, open-source PCB and EEPROM dumps `https://github.com/circuitvalley/Agilent_1152A_Smart_Probe_Patch` [O, fetched 2026-12-18]. Relevant to this project because it solves the same problem as the user's interface board (an old probe that must be recognised by a scope with a reduced AutoProbe interface).

- The 1152A needs **+4 V** only (it does not use the -5 V rail) and has **no ID EEPROM** (analog ID only). Several newer scopes have a cost-reduced AutoProbe interface with a **fixed +5 / -5 V** supply and no programmable rail; a fully featured AutoProbe interface sets the supply from the probe's Rp resistor (pin 7) [O].
- The mod is a small reversible flex PCB (no cut traces): a low-noise, high-PSRR **4 V regulator** from the 5 V rail plus a **2 kbit EEPROM** (24C02 class) for the digital "smart probe" ID. It is programmed with the dump of a **1158A** (4 GHz), so the scope detects a 1158A although the probe is a 2.5 GHz 1152A [O]. This is the same approach as the 46.4 k ID / 10 k Rs / EEPROM emulation on the user's AutoProbe board (see `Autoprobe\autoprobe\cad\REFERENCE_1152A_ANALYSIS.md`).
- EEPROM facts from the thread: the **checksum is at offset 0x02**; changing the bandwidth/model field is easy, but the scope reads **two more float fields** that the author could not interpret (consistent with the default offset and gain floats at 0x53 / 0x57 found by firmware analysis, section 2) [O, interpretation ?]. They matter for the offset: the scope uses them (together with the probe type) to turn the requested offset into the OFFSET current, so an emulated 1158A makes the scope assume the 1158A's offset/gain scaling, not the real probe's [?].
- The author had dumps of 1156A, 1158A and 1169A and asked for a 1157A dump (a 2.5 GHz probe, the best match for a 1152A); forum member TheSteve posted a 1157A dump (`1157A-US87654321.zip`, serial-numbered file); the author suspected it was a modified 1158A because the bandwidth field was unchanged [O, not verified].
- Practical consequence for the diff-probe: if the scope should show a sensible offset, choose the emulated probe type (EEPROM dump) so that its default offset/gain floats match the real offset network (R at pin 3 and the divider on the diff-probe board); see `doc\OFFSET_DESIGN.md` when available.

## 5b. Shared hardware for every AutoProbe project (2026-12-23)

The user's AutoProbe hardware is meant to be **reused in other projects** that use the AutoProbe interface (not only the diff-probe):
- **AutoProbe interface PCB** (`Autoprobe\autoprobe\autoprobe.kicad_*`) with R1 46.4 k (ID), R3 10 k (Rs = 5 V), 24C02 EEPROM (not programmed yet), OFFSET net with R2 + C1.
- **Plug enclosure v0.5** (`Autoprobe\autoprobe\cad\enclosure_v05\`) incl. the two-cable snap-in bush AP-M-107-B.
- **Printed cable clip** for the two cables (RF lead dia 2.7 + LiYY dia 3.9): standard part for ALL such projects; compact revision **DP-M-104-B** (user mark-up `cad\Probe_clip_update.png`: shorter, diagonally cut arms), **20 pieces to be printed once**; master files in `Autoprobe\autoprobe\cad\cable_clip\` (created by the enclosure agent) and the reference-design page `Mechanical_Hardware_Database\reference_designs\CABLE_CLIP_TWO_CABLE_AUTOPROBE.md`. **UPDATE 2026-12-23 21:30: DP-M-104-B is superseded by DP-M-104-C** (user's red proposal `cad\Cable_clip-conception.png`: compact rounded two-curl clip 11.47 x 7.10 x 8 mm, snap class once = applied at most twice; 20 pieces on one plate, 24 min 31 s, 5.79 g, 0 support); the master folder exists and is complete (README, MANIFEST, STL, drawing, print card, 3MF).
Index for future work: `D:\Ansys_proj\KnowledgeBase_sim_tools\catalog\AUTOPROBE_HARDWARE.md`.

## 5. Open points

- Check the real current limit and the resistor value the scope assumes for the emulated probe ID (measure the voltage on pin 3 versus the offset setting, scope-side); also measure how the displayed offset maps to the pin current (assumed: full-scale offset range of the emulated type = +-1 mA) [?].
- Check which EEPROM image is programmed in the interface board (not recorded), and whether R2 on the built board is 22k (schematic) or 4k7 (PCB / BOM) [O].
- Offset network: recommendation in `doc\OFFSET_DESIGN.md` (Part I, variants A and B) / `doc\BOM_VARIANT_A_OPA847.csv`, `doc\BOM_VARIANT_B_LMH6702.csv` (C13 removed, N2819A image); not built, not measured.
- Whether the scope allows overriding the 10:1 attenuation of an emulated type (the diff-probe has gain 1 into 50 ohm) [?].
- Status of 1153A / 1154A / 1155A / 1159A and the full list of Infiniium models with AutoProbe I [?].

## Sources

- `Autoprobe\US5939875.pdf` (patent), `Autoprobe\Agilent probe interface ( AutoProbe and Probe Id) - Page 1.pdf` (EEVblog), `Autoprobe\Hacking Keysight Autoprobe EEPROMs - Electronic Projects for Fun.pdf`.
- Keysight: `https://prc.keysight.com/Content/ProbeInterfaces.html`, `.../Browse by Scope/s_series.html`, `.../EXR_series.html`, `.../3000x_series.html`, product pages of 1130A, 1131A, 1152A, N2819A, N2795A / N2796A datasheet 5990-6480.
- EEVblog 1152A mod board thread and circuitvalley blog / GitHub `circuitvalley/Agilent_1152A_Smart_Probe_Patch` (section 4a).
- Simulation: `D:\Ansys_proj\diff_probe_sim\probe_offset_dc.py`, `probe_offset_design.py`, `eeprom_offset_floats.py` (results in `doc\OFFSET_DESIGN.md`); Keysight N2818A/N2819A data sheet 5990-4753, 1156A/57A/58A and 1152A user guide (section 2.2).
