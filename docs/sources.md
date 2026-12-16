# Source decisions

These records are short fact transcriptions and original board scenarios. They identify the exact document used. Public publishers may replace a file at the same URL. Recheck the revision before using the live file. The distributor PDF of D is archival evidence. No vendor PDF, CAD layout, firmware body, model weight or private design is distributed.

## Verification boundary

The [live source check](https://github.com/nazeeh111/SpecTrace/actions/runs/49842586828) matched the marked SCPS157D and SCPS157E PDFs, the imported KiCad and PIO files, and the following documents. The [supplemental check](../tools/check_sources.py) tests selected page markers and the complete byte fingerprint where recorded. A marker alone cannot establish which row or column a number belongs to.

| Source | Verified PDF pages | SHA-256 |
|---|---|---|
| TI SZZA036C | 1, 6, 8, 57 | `e4dab5bf9744ac9d57e6942f4e34847a6652ee2ed05886595904869f1cd3bb31` |
| Microchip DS30234D | 195, 211 | `ec1dfdc0a4acac30b8ba805e23f2c2e9914e5f0212b9d00b292a51f66abeac39` |
| Microchip DS80095A | 1, 3 | `e3892b1ea82675bc7f023f898ef643a8ae9134248c79342a7b2dfb05d874cff4` |

WS61, SK06 and RP2040 returned HTTP 403 to the runner. Their page transcriptions come from the published documents linked below. There is no runner-verified byte digest for those files or the unmarked 20-page PCA9517 copy. A blocked download gives no evidence about support.

## TI conventions

The [TI SZZA036C report, June 2016](https://www.ti.com/lit/an/szza036c/szza036c.pdf) separates stress limits (§3.3, pp. 6–7, Fig. 9 note 1) from recommended operating conditions (§3.5, p. 8) and electrical characteristics (§3.6, pp. 8–9). Read each row against the applicable header, supply, temperature, test circuit, current and notes. A typical column at one test point does not bound a production extreme. Figure 50 on p. 57 pairs minimum VOH with minimum VIH and maximum VOL with maximum VIL. SpecTrace checks the respective signed differences VOH − VIH and VIL − VOL. The load, power state and aperture need their own evidence. Equality clears an inclusive document threshold with zero reserve.

For passive bus edges see [TI SLVA689A §2, equation 5](https://www.ti.com/lit/an/slva689a/slva689a.pdf#page=3). The driver-off waveform approaches V∞ = VDD − I_leak R for a constant sinking load. The time between 30% and 70% of VDD is RC ln((V∞ − 0.3 VDD)/(V∞ − 0.7 VDD)). This reduces to about 0.8473 RC at zero leakage. Use low supply and high R, C and leakage. The solver rounds the upper bound up to one millionth of a nanosecond and withholds support if the modeled plateau cannot reach the upper crossing. The sink-current bound uses VDD_max/R_min plus leakage. This is a conservative drive requirement for the specified bus, separate from the DC VOL test.

## Pico and an addressable RGB pixel

[LED1 in Soldered Electronics' V1.0.0 board](https://github.com/SolderedElectronics/Smart-LED-WS2812B-Pixel-hardware-design/blob/2c71d3afad3cc23d7b4bba81b2f516e2b6e392ec/CAD/V1.0.0/WS2812B%20LED%20Pixel.kicad_pcb) supplies real connection facts. Its BOM value only identifies WS2812B. The proposed fit study declares two exact devices on that land pattern. It does not claim the product shipped with either. PAD2 feeds DIN and PAD4 carries DOUT. Assume one pixel, no downstream receiver, common ground, 25 °C, 5 V at the LED, direct Pico GPIO at 3.3 V IOVDD, 4 mA drive with corresponding load bound, a 10 mA bank envelope and the stated timing contract.

- [RP2040 RP-008371-DS-2, build 4c5ccacb2c2f dated 19 November 2026](https://pip-assets.raspberrypi.com/categories/814-rp2040/documents/RP-008371-DS-2-rp2040-datasheet.pdf#page=593) has printed p. 592 in PDF page 593. Table 646, the digital I/O rows for 3.3 V, gives VOH ≥ 2.62 V and VOL ≤ 0.5 V with the selected drive setting. The comment and p. 594 matter. An unloaded nominal rail cannot stand in for the high output guarantee.
- [SK6812 RGB 12 mA, SPC/SK6812 rev. 06 of 2 January 2019](https://www.normandled.com/upload/201805/SK6812%205050%20Datasheet.pdf#page=6) uses the white, clear default codes from §7. At the 5 V row condition, §10 puts VIH at 0.7 VDD, leaving −0.88 V. The 800 kHz value in §11 is typical. Read §12 together with p. 7 notes 2–3 and §15. The code period must reach 1.2 µs.
- [WS2812B-V5/W rev. V6.1 of 8 September 2022](https://www.world-semi.com/web/userfiles/productfile/WS2812B_V5WDatasheet_V6.1_EN.pdf#page=3) gives a different threshold. At 5 V and 25 °C on p. 3 the 0.63 VDD minimum needs 3.15 V. The replacement loses **0.53 V** on the high and clears the low by 0.20 V. Input leakage is specified at the rails. The +3.7 to +5.3 V entry on p. 2 is in absolute ratings. No inference from these entries establishes a complete powered or off-state envelope.
- [Raspberry Pi's PIO program at 0d62f75](https://github.com/raspberrypi/pico-examples/blob/0d62f75bafc2c8120d3276c3343d1a9195e909e9/pio/ws2812/ws2812.pio) gives 3, 3 and 4 cycles. With an ideal 800 kHz bit rate the four intervals T0H/T0L/T1H/T1L are 375/875/750/500 ns. T1L misses the V6.1 minimum by **80 ns**. Extending this one pulse alone would also change the symbol period. The 300 µs reset and first-access delay are scenario requirements. Oscillator uncertainty, quantization, duty distortion, enable sequencing and actual bank loading must be verified at the pin.

The [second starting installation](../src/spectrace/examples/pixel-shifted.json) already has a translator and different pulse widths. The high and individual pulse bounds clear under those assumptions. Overall support remains unknown, including off-state behavior, guaranteed current and land verification. Neither adding the translator nor rewriting the loop is permitted in the direct installation.

## TI PCA9517DR versus TCA9517DR

| Source | Finding for required clock stretching across the repeater |
|---|---|
| [SCPS157D, 20 pages, March 2012](https://datasheet.octopart.com/PCA9517P-Texas-Instruments-datasheet-13281598.pdf#page=1) | Unknown in this copy alone. Page 1 transitions directly from unpowered tolerance to ordering. Page 12 records removal of affirmative support references in B→C and a marking change in C→D. |
| [SCPS157D, 23 pages, March 2012](https://atta.szlcsc.com/upload/public/pdf/source/20140425/1457707046536.pdf#page=1) | Failed. The copy carrying the new-design warning explicitly rules out both functions immediately before ordering information. Both copies bear the same revision code. Neither supports stretching. |
| [SCPS157E, June 2014, p. 1 §2](https://www.ti.com/lit/ds/symlink/pca9517.pdf#page=1) | Failed. The final paragraph explicitly excludes cross-repeater stretching and arbitration. The D→E entry on p. 2 adds four errata. It does not establish support in D. |
| [SCPS157E, p. 10 §8.2.1 and Fig. 5](https://www.ti.com/lit/ds/symlink/pca9517.pdf#page=10) | A separate B-side rise-time accelerator restriction concerns overshoot around the static offset. Removing acceleration would not erase the independent §2 prohibition. |
| [SCPS242D, July 2017, TCA9517 §9.3.5](https://www.ti.com/lit/ds/symlink/tca9517.pdf#page=11) | A different part. The hand-off needs overshoot control. No measured or otherwise proven hand-off bound is supplied here. Sections 10.2.2.1–2 on p. 13 discuss pullups and contention. |

The [other 20-page mirror](https://www.elektronikjk.com/elementy_czynne/IC/PCA9517.pdf#page=1) can be unavailable. The Octopart copy was read directly on pp. 1, 4, 5 and 12. A live runner retrieved and verified the SHA-256 of the marked D and TI E copies. It could not fetch the 20-page file, which has no verified byte digest in these fixtures. See [the live probe](../tools/check_ti.py) for the checks and the optional third result.

The declared I²C position needs stretching without B-side acceleration. At 3.3 V on B, SCPS157E §6.3 note 2 reserves 0.3 VCCB for the first low. Use the §6.5 VILC maximum of 0.4 V for a subsequent low. A declared 0.35 V has 0.05 V margin. Section 6.6 requires 100 ns before START and after STOP, with both sides idle per note 1. Treat the marked D copy and E as negative evidence. The silent D copy alone cannot establish a prior endorsement. An initial fixture incorrectly paired that silent interpretation with the marked archive URL. The live content check exposed the mismatch, and the two source records now have separate identities. The separate fictional [E1](../src/spectrace/examples/E1.json) exercises a supported-to-failed numerical correction.

## A manufacturer correction with a numeric reversal

The fictional E1 example exercises a complete positive decision. The Microchip pair demonstrates a narrower, real timing reversal with other duties deliberately open.

Use the [PIC16C64A-04/P](https://www.digikey.ca/en/products/detail/microchip-technology/PIC16C64A-04-P/249100) at silicon revision A in continuous SPI target mode. The unchanged board supplies 1,180–1,220 ns high, 1,500–1,600 ns low and an instruction cycle TCY of 1,000–1,010 ns. These are hypothetical pin bounds. [Microchip DS30234D p. 205, parameter 2](https://ww1.microchip.com/downloads/en/DeviceDoc/30234D.pdf#page=205) gives TCY = 4/FOSC. The maximum instruction period controls both minima.

| Evidence for the A suffix | High minimum at 1,010 ns TCY | High margin | Low margin |
|---|---:|---:|---:|
| [DS30234D p. 211, Table 19-8, 71* and 72*, Min](https://ww1.microchip.com/downloads/en/DeviceDoc/30234D.pdf#page=211) | 1,010 + 20 = 1,030 ns | +150 ns | +470 ns |
| [DS80095A p. 3, Table 2, 71 and 72, Continuous, New Specification Min](https://ww1.microchip.com/downloads/aemDocuments/documents/OTH/ProductDocuments/Errata/80095a.pdf#page=3) | 1.25 × 1,010 + 30 = 1,292.5 ns | −112.5 ns | +207.5 ns |

Table 19-8 marks the original bounds as characterized without production testing. Its dagger applies to the center column. The erratum's note 1 ties 73A to the 71A/72A single-byte option. Its 40 ns alternative is inapplicable to the continuous transfer. The no-A PIC16C64 uses [Table 18-8 on p. 195](https://ww1.microchip.com/downloads/en/DeviceDoc/30234D.pdf#page=195). Its evidence remains unchanged. The date for D records the 1997 marking on the specification pages, without inferring an issue month from the contact appendix. The errata sheet bears the 2/01 printing on p. 8.

Only the SCK connection is supplied. No conclusion about the rest of the pin map, configuration words, executable image or startup sequence follows. The high-time **requirement** moves from supported to failed. The **position** moves from unknown to failed. The 112.5 ns change is local to one bound and would require checking the clock period and all other requirements again.
