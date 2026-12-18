# Reference analysis: original Keysight/HP 1152A AutoProbe plug (Circuit Valley page)

Source: <https://www.circuitvalley.com/2023/05/agilent-keysight-1152a-active-probe-smart-probe-eeprom-.html>
("Agilent Keysight 1152A Active Probe Autoprobe Smart Probe, Probe ID Mod Patch", Gaurav Singh, 27 May 2023).
Analysed 2026-12-18. The page has no comments. Photos in [reference_1152A/](reference_1152A/) are private reference copies
(source page above, not for redistribution). Related repository named on the page: `github.com/circuitvalley/Agilent_1152A_Smart_Probe_Patch`
(PCB source and EEPROM dump; not downloaded). Labels: [V] read from the page or photos, [O] observation from the photos, [?] not verified.

## What the page is about

A flex-PCB "Smart Probe Patch" soldered onto the 9-pin AutoProbe contact strip of an HP/Agilent 1152A active probe (10:1, 2.5 GHz,
100 kohm / 0.6 pF, max 40 V peak, CAT I, 50 ohm termination) so that the probe works with scopes that have a limited AutoProbe interface
(only +-5 V, no programmable supply) and gets a digital Probe ID [V]:

- 4 V regulator with good PSRR for a +5 V input (U2, ferrite FB1, C1-C3) and a 2 kbit EEPROM (U1, I2C CLK and SDA) on the flex.
- Resistor changes on the probe board: Rp (programming) to 10 k 1 % for a 5 V input; RID to 46.4 k 1 % for the EEPROM digital ID; ferrite bead removed.
- The probe does not use -5 V. The flex has a ground flap folded back and soldered to the original ground point (no short to the enclosure).
- Pin table in the 1152A context: 1 +5 V, 2 -5 V, 3 offset, 4 data, 5 and ring probe ID, 6 clock, 7 unused, 8 -12 V, 9 +12 V [V]
  (see [reference_1152A/autoprobe_pin_table_1152A.png](reference_1152A/autoprobe_pin_table_1152A.png)).

**Link to the user's AutoProbe PCB [O]:** `autoprobe.kicad_pcb` carries R1 = 46.4 k (the RID value of this page), R3 = 10 k (Rp for 5 V),
U1 = M24C02 (2 kbit I2C EEPROM) and R2 = 4.7 k (pull-up): the board follows the same Probe-ID scheme.

## Mechanical cues taken from the photos (relative proportions only; the page gives no dimensions [?])

1. **Overall shape** [O]: slim, light-grey "paddle": wide at the front, tapering to a ribbed strain-relief boot and the cable; tapered
   internal PCB (PCB 01152-66502 REV A, trapezoid, mounting holes at the corners).
2. **Front face** [O]: D-shaped outline; the 9 gold spring contacts sit in a straight row along the flat edge, with small square
   alignment pockets at both ends of the row; the BNC with a bayonet shroud is in the middle. A vertical split line crosses the front face:
   the housing is a two-part shell.
3. **Top** [O]: sticker label (type, bandwidth, impedance, input limit) and a grey slide latch beside it, "hp" logo.
4. **Inside** [O]: the contact strip is a black plastic block with 9 pins; the pins lie **in the PCB plane** and extend beyond the board's front edge;
   the PCB plane is parallel to the plug axis. This is the same arrangement as the user's board (J1 pads in one row, needles along the
   board) and confirms the choice of mounting the PCB parallel to the plug axis.

## How the new enclosure uses it

| Cue from the 1152A | Used in `enclosure_v01` |
|---|---|
| Tapered paddle with ribbed cable end | shell lofted from the body outline to an oval cable boot with circumferential grooves |
| D-shaped front, contact row along the flat side, BNC in the middle | unchanged STL body (nose, 9 holes, dia 15 bore) |
| Two-part shell split near the contact plane | the J2/flat side hump is a separate cap; the PCB slides into card guides |
| PCB plane parallel to the plug axis, pins in the board plane | same arrangement, needles soldered along the board |
| Slide latch and label on top | not implemented (the user's design locks with the BNC bayonet and the lever); label recess is a candidate for v0.2 |
