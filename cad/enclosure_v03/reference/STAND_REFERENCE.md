# Magnetic dial-indicator stand: holder reference data

Purpose: size the printed rear mount (round stem and/or dovetail) of the diff-probe enclosure so that a typical magnetic indicator stand can grip it.
Research date: 2026-12-23. Labels: **[V]** = read from a source document (URL + page given), **[?]** = typical value from memory / interpretation / not confirmed.

## 0. Local search result (nothing relevant found)

| Place searched | Result |
|---|---|
| `...\diff-probe\doc\odgietka_4mm.pdf` | TME page for FIX&FASTEN FIX-4.0X25-WH cable strain relief (4 mm bore, 25 mm). Not a stand. |
| `...\diff-probe\doc\15517ESSENTRA.pdf` | Image-only PDF (no text layer); not checked further, filename suggests an Essentra part. Not relevant to stands. |
| `D:\Ansys_proj\Mechanical_Hardware_Database` (md/csv), `KnowledgeBase_sim_tools\catalog`, `Probe_Station\Probe_holder`, AutoProbe `cad\` (md/csv/py/scad) | No entry for dial-indicator stands, indicator holders, stems or the dial-gauge dovetail. Only the project's own earlier note: stem dia 8 mm, root cone r 4.8 (`Mechanical_Hardware_Database\case_studies\DIFFPROBE_ENCLOSURE_V01_LESSONS.md`). |
| SharePoint team DB inventory | Not searched (not needed; the question is a catalogue-data question). |

## 1. Candidate stands / holders found

Saved files are in `C:\Users\RWache\OneDrive - Rockwell Automation, Inc\Simulation tools\kicad_proj\diff-probe\cad\enclosure_v03\reference\`. Licence note for all saved PDFs: public manufacturer catalogue / datasheet pages, saved for internal engineering reference only, not redistributed. The ISO 463 preview was viewed but **not saved** (ISO copyright); only dimension values are quoted below.

| Maker / model | URL | Bore diameters of the indicator clamp | Bore depth / clamp length | Dovetail | Saved file |
|---|---|---|---|---|---|
| Mitutoyo 7033B / 7032B / 7031B universal magnetic stand (Series 7) | https://cdn.grovesindustrial.com/pdf/sds/Mitutoyo_7010S_Specification_Sheet.pdf (catalogue p. F-61) | 6, 8, 9.53 (3/8") mm stacked in one head [V] | Not dimensioned. Head shown 12.7 mm wide next to the "Dovetail" label (probably clamp head width, meaning unconfirmed) [?] | Yes. Cross-section: 60 deg included angle, 6.4 mm and 1.4 mm labelled at the groove [V, meaning of 6.4/1.4 = opening width/depth is my reading, ?] | `Mitutoyo_7010S_Specification_Sheet.pdf` |
| Mitutoyo 7010S-10 / 7011S-10 / 7010-10 (crossbar type) | https://app.generaltechshop.com/assets/catalog/Mitutoyo_7010S-10_Magnetic_Stand.pdf ; https://shop.mitutoyo.eu/web/mitutoyo/en/all/PR/7010S-10/datasheet.xhtml (403 for scripts, PDF copy works) | Stem hole 4 mm, 8 mm (with bush 02AZC291), 3/8" (9.53 mm) [V]; crossbar clamp bores drawn as ø6 and ø9.53 on the 7010S drawing [V] | Not given | None | `Mitutoyo_7010S-10_Magnetic_Stand.pdf` |
| Mitutoyo E2026 catalogue page (7010..7033 table) | https://www2.mitutoyo.co.jp/eng/useful/catalog-2026/seo/0369.html | 7014E: 4 mm, 3/8"; 7031/7032/7033: 6, 8, 3/8" + dovetail [V] | Not given | Provided on 7014, 7014E, 7031-7033 [V] | link only |
| NOGA Platinum articulated arms NF/DG/MG 3200 (universal swivel clamp) | https://www.noga.com/wp-content/uploads/2025/12/CA97E0921-Noga_PLATINUM.pdf (p. 6); https://www.noga.com/product/mg-holder/ | 6, 8, 3/8" [V] | Not given | "Dovetail 1/4"" (= 6.35 mm) [V, p. 6]; drawing shows three bores plus dovetail slot in a row | `Noga_PLATINUM_catalog.pdf` |
| NOGA FA1100 (Euro clamp: 8 mm + dovetail), FA1400 (universal metal swivel clamp: 6, 8, 3/8" + 1/4" dovetail), FA1300 (plastic, 8 mm + 1/4" dovetail) | https://www.noga.com/product/nf-holder-european-standard/ ; https://www.travers.com/product/noga-fa1300-indicator-holder-clamp-57-080-042 | see left | Not given | 1/4" dovetail [V] | link only |
| INSIZE 6200/6201/6202 magnetic stand | http://www.insizeindia.com/wp-content/uploads/2017/05/MAGNETIC-STAND_6201.pdf | stem hole 4 mm, 3/8" with bush 8 mm [V] | Not given | None | `INSIZE_MAGNETIC-STAND_6201.pdf` |
| Hoffmann 441150 290 (NOGA MG, Hoffmann datasheet) | https://cdn.hoffmann-group.com/dsh/de-DE/dsh_de-de_47417.pdf | 8, 6, 3/8" and "devices with holding prism" [V] | Not given | prism/dovetail (no dims) | `hoffmann_dsh_de-de_47417.pdf` |
| ASIMETO 602-03-1 | https://www.travers.com/product/asimeto-602-03-1-rigid-magnetic-indicator-holder-57-020-755 | 3/8", 8 mm, dovetail and lug back [V] | Not given | yes, no dims | link only |
| Misumi / NOGA long arm 223005332000, Sartorius PH4016 / FA1410 | https://uk.misumi-ec.com/vona2/detail/223005332000/ ; https://www.sartorius-werkzeuge.de/category/484848EB2308EAD50124BA18ECC65C09/5501104016 | 6, 8, 3/8" + dovetail [V] | Not given | yes, no dims | link only |
| Polish retail (kammar24.pl NOGA NF10403; limit-tools.com) | https://www.kammar24.pl/statyw-magnetyczny-do-czujnikow-zegarowych-1285mm-nf10403-noga-p-21903.html | Ø8 + "jaskolczy ogon" [V] | Not given | yes, no dims | link only |
| Kroeplin (quality-tools-shop.de listing) | https://quality-tools-shop.de/kroeplin-halterung-fuer-schnellmesstaster.html | Kroeplin holders use "Aufnahmeschaft Ø8 h8" for stands with Ø8 mm bore [V] | Not given | n/a | link only |

TME / WZ Narzedzia / Conrad / Mouser / Unite: searched via web search; no drawing with bore depth or dovetail dimensions surfaced. Not exhaustively browsed (shop pages were not reachable via the search tool).

**Finding: no source found gives the bore depth (clamp length) of the indicator holder.** Manufacturers dimension only bore diameters, arm lengths and base sizes.

## 2. Standard definitions

### ISO 463:2006 (mechanical dial gauges), Table 1, size classification by bezel diameter D1 [V: SIS preview, https://www.sis.se/api/document/preview/907127/ , p. 2, Table 1]

| Bezel class (mm) | 30 | 40 | 60 | 80 | 100 |
|---|---|---|---|---|---|
| Stem diameter D2 | 8 h6 | 8 h6 | 8 h6 | 8 h6 | 8 h6 |
| Stem (cylindrical) length L1, minimum | 8.5 | 10 | 12 | 15.5 | 9.5 |
| Optional clamp (collar) diameter D6 | 28 h6 | 28 h6 | 28 h6 | 28 h6 | 28 h6 |

- Fig. 1 of the standard shows L1 as the straight stem length from the housing to the plunger neck (this is the length a holder can grip). The preview text rendering shows "W 8,5" etc.; I read the symbol as "at least" [?, symbol glyph garbled in the extracted text].
- The standard also says the stem clamping "shall be applied to the minimum extent necessary" and the lug back plate is an alternative mount (clause 4.1) [V].
- Real example, Mitutoyo 2046S-60 (bezel 57 mm): stem ø8 (tolerance ø8 -0.005/-0.020 shown on drawing), stem straight length F = 12.3 mm, tip length G = 29.2 mm [V: `Mitutoyo_2046S-60_datasheet.pdf`, https://www.tester.co.uk/files/get/download/id/10328/mitutoyo-series-2-graduation-dial-indicator-2046s-60-datasheet.pdf]. This matches L1 >= 12 for the 60 class.
- Back lug of that indicator: lug hole ø6.5, lug height 16 mm [V, same datasheet p. 2, drawing]. Lug dimensions are not part of ISO 463 text in the preview; DIN 878 / DIN 2270 text was not obtained [?].

### DIN 878 / DIN 2270, dovetail
- DIN 878 is the German dial-gauge standard (stem Ø8 h6, lug back option); I could not retrieve the standard text [?].
- Dovetail ("swallow tail") for lever-type test indicators is covered by ISO 9493; text not obtained [?].
- From holder catalogues: the clamp dovetail slot is called "1/4"" by NOGA (= 6.35 mm) [V: Noga catalog p. 6] and drawn by Mitutoyo with 60 deg included angle, 6.4 mm and 1.4 mm [V: Mitutoyo F-61 detail next to the 7033B view].

### Clamping screw (typical)
Holders clamp the stem with a knurled/thumb screw or a clamp knob that closes a split or slotted block around the stacked bores (Noga Platinum p. 4 photo: knurled top knob and a red lock knob; Mitutoyo 7010S crossbar block with one thumb screw) [V, photo level]. Thread size of the clamp screw is not documented in the sources [?, typical M4-M5].

## 3. Typical numbers read from drawings (Mitutoyo F-61)

| Item | Value | Label |
|---|---|---|
| Stacked bores in universal clamp | ø9.53 (3/8"), ø8 (via bush on some), ø6 | [V] |
| Crossbar clamp bores 7010S | ø6, ø9.53; crossbar rod ø10 / upright ø12 | [V] |
| Dovetail section: included angle | 60 deg | [V] |
| Dovetail section: 6.4 / 1.4 mm | opening width 6.4, depth 1.4 (reading) | [V numbers, ? meaning] |
| Universal clamp head thickness | 12.7 mm | [? meaning] |
| Mounting thread of the arm to base | M8 x 1.25 (NOGA, Mitutoyo) | [V] |

## 4. Recommended design numbers

| Parameter | Value | Source | Label |
|---|---|---|---|
| Round stem diameter | 8.0 mm nominal (ISO 463: 8 h6 = 7.991 to 8.000). Print the stem at 7.85 to 7.95 mm so it enters a bore of about 8.0 to 8.02 and the screw can bite; plan test print [?] | ISO 463 Table 1; Mitutoyo 2046S drawing | [V] nominal, [?] print offset |
| Alternative bores in the same clamps | 6 mm, 4 mm (Mitutoyo/INSIZE) and 3/8" = 9.53 mm. 8 mm is the only size present in every holder family found | sections 1 | [V] |
| Minimum engagement length of a round stem | ISO 463 says indicators have a straight stem of at least 8.5 / 10 / 12 / 15.5 mm; real indicator 12.3 mm. Use **printed straight stem length 15 mm minimum, recommended 16 to 20 mm** (range 12 to 20 mm). Reason: it exceeds the gripped stem of real indicators and covers the clamp head (12.7 mm, probably thickness) with margin; longer than ~20 mm gains little and the stem protrudes into the neighbouring bores. Bore depth itself was **not found** in any source | ISO 463 Table 1 p. 2; Mitutoyo 2046S F = 12.3; Mitutoyo F-61 12.7 | [V] L1 values, [?] recommended 16 to 20 mm |
| Clamp-collar option | ISO optional collar ø28 h6 is not needed for a stand | ISO 463 | [V] |
| Dovetail, included angle | 60 deg (30 deg each flank) | Mitutoyo F-61 | [V] |
| Dovetail, width | 6.35 mm (1/4") to 6.4 mm at the narrow (opening) side | Noga p. 6; Mitutoyo F-61 | [V] |
| Dovetail, height (flank depth) | about 1.4 mm (neck-to-undercut) for the groove; make a printed male rail 1.2 to 1.4 mm high | Mitutoyo F-61 | [V] number, [?] use as rail height |
| Dovetail, length | not dimensioned; typical holders are about 12.7 mm wide in the clamp, so a rail 15 to 20 mm long is enough | Mitutoyo F-61 (12.7) | [?] |
| Typical test-indicator dovetail rail (back of the indicator) | width about 8 mm over flanks with 60 deg; I could not confirm | memory | [?] |
| Back lug (alternative mount, clamped by a lug holder) | hole ø6.5, lug height 16 mm, thickness about 3 mm | Mitutoyo 2046S drawing (thickness unconfirmed) | [V] hole and height, [?] thickness |
| Printed-material margin | Plan an M3 / M4 clamp-screw tip pressing on the stem: add a flat on the stem or keep the wall thick; test with PETG creep | own engineering judgement | [?] |

### Confidence
- Stem Ø8, 3/8" and 4/6 mm alternatives, 60 deg dovetail, 1/4" dovetail width: high.
- Stem length 16 to 20 mm: medium (derived from ISO L1 and indicator F = 12.3 mm, not from a measured holder bore).
- Dovetail rail height/length: low. Recommend measuring the user's actual stand (bore depth with a depth gauge or the shank of a ø8 pin, dovetail slot with calipers) before the final print.
