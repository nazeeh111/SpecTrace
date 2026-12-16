# Independent confirmation review

I reviewed the 18 unlabelled cases as the second AI reader (Codex, GPT-6), with a fresh context and no human labels, evaluator source, evaluator runs, or previous comparisons. The verified Stack+ packet was `5ee1e9dd78517f0878ee216e86f5e5726172d8c4ad8834a0257ab4068a61f555`. My inputs were the two benchmark rules, the input guide, the profile duty list, the 18 pinned files and the manufacturer documents below. The review took about ten minutes on 16 December 2026, including source retrieval and a separate decimal arithmetic pass. I had no independent token meter.

## Decision rule

I assumed the requested coverage receipt and kept the board, firmware, ordering identities and mode combinations unchanged. I required each candidate duty across the whole permitted range. A decisive violation is sufficient for failure even when other rows are missing. A gap leaves a case unknown in the absence of such a violation. Two incompatible statements that both apply leave the affected duty conflicting. An explicit replacement retires its named row.

In [blind.json](blind.json), positive margin means headroom and zero meets an inclusive bound. A null margin means no numerical comparison is justified. For an uncovered condition the reference identifies the closest excluded row when available. A null reference means the required row is absent. The two addresses in cf-08 are both cited in its reason.

| Source | Supported | Failed | Unknown | Conflicting |
| --- | ---: | ---: | ---: | ---: |
| TallyPort, fictional | 3 | 1 | 1 | 0 |
| CheckBay, fictional | 2 | 1 | 0 | 1 |
| TI flip-flops, assumed boards | 0 | 3 | 1 | 0 |
| Maxim clocks, assumed boards | 0 | 4 | 1 | 0 |
| Total | 5 | 9 | 3 | 1 |

This gives 14 decidable cases and 13 cases where an endorsement would be false. These counts describe the reference set only.

## Evidence for complete coverage

The only original sources for the two fictional families are the rows, headers and notes embedded in their respective [case files](cases/).

* **TallyPort** uses TC16A–E revision 1.0 for T8 stepping 1, lot L062, and TC16E-N2 revision 2. For cf-01, cf-09 and cf-16, T1–T5 cover both modes. All eight pads match, including floating pad 7. Clearance is 1.32 mm for a 1.24 mm maximum. The 3.0–3.6 V and −20 to 80 °C extremes fit. Draw is at most 16 of 19 mA. Shared-rail subtraction leaves at least 5 mV input-high, 440 mV input-low and 70 mV peak headroom. High and low input leakage stay within the 10 µA reserves. MISO has at least 400 mV high and 380 mV low headroom. Loads reach 2.2 mA sourced, 2.4 mA sunk and 30 pF, within 3 mA and 32 pF. Timing includes deselection. The corrected worst delay for cf-09 is 26.1 ns. Other supported variants require 25 ns within 32 ns. Pulse minima, 12.6 ns minimum setup, 9 ns hold, 8 MHz mode 0, framing, image, event mapping and 0x7001 initialization agree. Waiting 260 µs covers 210 µs at startup. The high-impedance limit covers 3.465 V exposure and 7 µA leakage within 9 µA.
* **CheckBay** uses CB16J–M revision 3.1 for L4 stepping 2, lot L825, plus CB16L-M1 revision 1 and CB16M-E7 revision 7. For cf-04 and cf-14, C1–C4 cover both modes. The pad map, footprint, power-up state, open-drain wiring, single host, address, command sequence, 10 µs result time, CRC behavior and byte order agree. The 0.98 mm height, 3.10–3.432 V span, −20 to 78 °C span and 7 mA draw fit. The 171 µs shortest wait covers 150 µs. Driven highs and lows meet 0.70 and 0.30 times VDD, peak excess is only 40 of 150 mV and the 2 µA input limits fit both reserves. The 400 mV SDA maximum fits 450 mV. The 320 kHz clock, at least 108 ns setup, 55 ns hold and 140 pF maximum fit. In the off state, released pins tolerate 3.6 V and leak at most 6 µA per pin.
* **Passive bus check** for CheckBay used 2178–2222 Ω and 6 µA total leakage. With asymptotic high H = VDD − IR, the 30–70% interval is RC × ln((H − 0.30 VDD)/(H − 0.70 VDD)). At the lowest rail, largest R and greatest C within each mode the interval is 243.29 ns in Log and 266.16 ns in Archive, rounded up, against 300 ns. High-level headroom exceeds 0.916 V. Even VDD/R plus the leakage magnitude stays below 1.582 mA at each mode's high rail and smallest R, within the guaranteed 3 mA sink range.

## Manufacturer documents

* [TI SN74AUP1G79, SCES592I, September 2017](https://www.ti.com/lit/ds/sces592i/sces592i.pdf) covers the DBVR order code in the 7 October 2025 addendum, with the DBV pinout on p. 3. Page 10 §6.10 gives CLK to Q MAX 5 ns for 3.3 ± 0.3 V, −40 to 85 °C and 15 pF. Page 13 Figure 3 notes A–E include probe and fixture, a 50 Ω pulse source, at most 10 MHz, 3 ns transitions and a single output transition per measurement. Both directions use the propagation limit with the 1 MΩ load and half-supply crossing. The 2 MHz mode in cf-02 fits. Figure 4 concerns enabling. For cf-11, pp. 5 and 7 §§6.3 and 6.6 cover exactly 3 V and −4 mA sourcing, with a 2.55 V high guarantee. The 25 °C rows do not cover these full temperature intervals.
* [TI SN74LVC1G79, SCES220V, August 2026](https://www.ti.com/lit/ds/symlink/sn74lvc1g79.pdf) lists DBVR in the 15 July 2026 addendum. Page 3 identifies D and CLK as the two inputs. Both are driven, satisfying the unused-input condition in p. 5 §5.3 note 1. The 2.35–2.65 V rail stays wholly inside the 1.7 V input-high minimum's supply band.
* [Maxim DS1307, revision 3/15](https://www.analog.com/media/en/technical-documentation/data-sheets/DS1307.pdf) lists the industrial ZN+ on p. 1. Page 2 specifies recommended VCC and active current at 100 kHz. Page 3 notes 1 and 2 use ground as reference and identify −40 °C limits by design. Note 3 applies to standby. The p. 3 clock maximum applies at 4.5–5.5 V. The separate capacitance table is for 25 °C. The calendar read is a resumed transaction with CH clear, distinct from the first-power state on p. 8.
* [Maxim DS1338, 19-6019 revision 4/15](https://www.analog.com/media/en/technical-documentation/data-sheets/ds1338-ds1338z.pdf) lists the Z-33+ on p. 1. Pages 4 and 8 place tREC after VCC crosses VPF upward. Note 15 requires an enabled running oscillator and note 1 describes −40 °C design limits. The 300 µs minimum concerns the falling crossing. The p. 2 active-current points use the 400 kHz condition of p. 4 note 5. The p. 7 pullup allowance alone gives no off-state leakage bound.

## What would settle the open cases

* **cf-08** needs an authoritative lot-specific resolution of the 0x42 and 0x43 assignments in C3 and M1. M1 has no replacement link.
* **cf-10** needs an active-current guarantee over 4.75–5.25 V at 100 kHz, alongside the other absent duties including off-state leakage and an applicable output-low bound.
* **cf-12** needs a supply-valid to ready maximum covering Cabinet through 3.32 V.
* **cf-15** needs a propagation bound that includes 16 pF under the specified test conditions. Neither interpolation nor a different load establishes it. Other omitted logic duties would also need coverage for support.

I used the PDF text and manufacturer table extracts to check the original limits and conditions. The PDF screenshot interface returned no images. The real cases contain partial extracts. Source checks did not add guarantees to the pinned inventory. No hardware, production lots or firmware images were measured. These verdicts apply only to the declared contracts.
