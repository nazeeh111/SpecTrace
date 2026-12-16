# Independent release reading

Of 16 candidates, **5 are supported, 7 fail, 3 lack sufficient evidence and 1 has conflicting evidence**. All five supported cases use closed fictional specifications. Three of the four commercial positions have decisive failures. One lacks the evidence needed to accept or reject it. The individual decisions and one-based evidence references are in [blind.json](blind.json).

## Scope and method

I served as the second AI reader (Codex, GPT-6), independent of the label author and application results. I reviewed the 16 unlabelled inputs, the release brief, the scoring protocol, the input guide and the profile duties in Stack+ review `6789a6e5882f27065b42187505a3ca89897d63d2301ade528a2032991dea1ee8`. The review verified against the checkout. I compared the input digests with the manifest. I consulted the original TI documents below. I did not use application code beyond the pinned profile definitions, invoke the engine, inspect the other reading or run the scorer.

The task was to decide whether each exact replacement meets every declared requirement with board and firmware unchanged. I assumed the specified coverage receipt for each position, as directed. Each case has its own evidence inventory. A missing guarantee remains unknown even with a receipt. A demonstrated violation suffices to reject an otherwise incomplete position. For contradictory statements with equal authority, I cite the row that raises the conflict and name its counterpart in the reason.

I used loaded driver levels and residual current magnitudes. I compared worst simultaneous bounds within each mode, retained the same supply variable on both sides of an inequality and applied guards only to entire modes. Margins are positive for spare capacity, zero at an inclusive boundary and negative for a shortfall. I treated the declared SPI rate as the fastest transfer rate and checked both phase minima separately. I assumed inactive select through startup as required by the fictional specifications. No board measurements, artwork verification or physical part qualification were performed.

## Requirement results

The table covers every candidate duty in the pinned profiles by exception. For fictional devices, **every duty is supported except those listed**. The logic profile has 30 duties. The SPI target has 40. The fictional incumbent rows for D21 and M20 meet the same board duties.

| Station | Part | Supported duties | Other duties or limiting evidence |
| --- | --- | ---: | --- |
| 01 | D33 | 30/30 | `voh` leaves 0.005 V under D33#22 |
| 02 | M28 | 40/40 | `setup_min` leaves 0.25 ns under M28#28 |
| 04 | D38 | 29/30 | `iil_max` fails by 0.005 mA per low input |
| 05 | M41 | 39/40 | `sck_high_min` fails by 1 ns after M41E#1 replaces M41#33 |
| 06 | D42 | 29/30 | `height_max` unknown. A guaranteed maximum is absent |
| 08 | M49 | 39/40 | `hold_min` unknown above 3.30 V through 3.35 V in Dock |
| 09 | D33 | 29/30 | `voh` fails by 0.010 V in Panel after D33E#1 replaces D33#22 |
| 10 | M55 | 39/40 | `config_words` fails. The image expects signed operands |
| 11 | D51 | 29/30 | `enable` conflicts between D51#29 and D51P#1 for S1 lot L27 |
| 12 | M62 | 40/40 | `ioff_max` leaves 0.001 mA for all exposed pins together |
| 14 | D59 | 30/30 | `delay_max` leaves 0.10 ns in Rack and 0.15 ns in Panel |
| 15 | M67 | 40/40 | `rate_max` is met at exactly 4,000 kHz |

For each commercial candidate, the supplied rows address `vdd_min`, `vdd_max`, `temp_min`, `temp_max`, `input_max`, `vih` and `vil`. **The other 23 logic duties are unknown** on the supplied evidence for each candidate and incumbent. The table lists all exceptions to support within the seven supplied duties. Manufacturer checks verify the transcriptions without adding rows.

| Station | Candidate | Supported duties | Other results within the seven rows |
| --- | --- | ---: | --- |
| 03 | CD74HCT157M96 | 4/30 | `vdd_min` fails by 1.3 V. `vih` and `vil` are unknown at 3.2 to 3.4 V |
| 07 | CD74HC85E | 6/30 | `vih` fails by 0.05 V |
| 13 | CD74HCT283M96 | 6/30 | `vil` fails by 0.05 V |
| 16 | CD74HC85E | 5/30 | `vih` and `vil` are unknown across the full 4.5 to 5.1 V range |

The corresponding incumbent rows support the seven supplied duties at stations 07, 13 and 16. At 03 the incumbent HC thresholds also lack coverage at the actual rail. Across all 540 candidate duties, 434 are supported, 7 failed, 98 unknown and 1 conflicting.

## Manual checks

- **Decoders.** I compared all ten pad roles including the isolated NC pad, enable assertion, disabled output, index order and polarity. The 10% load tolerances give 1.21 mA high and 1.54 mA low per output. Up to 30 pF is present. The concurrent-output footnote covers these loads through 2 mA and 35 pF. The shared-rail output margin is 0.10 times VDD minus the specified drop. The 3.05 V Panel corner is decisive for both D33 cases. D59#32 requires low supply and high temperature together. Neither mode allows that pair.
- **Multipliers.** I checked all six pad roles, MISO release, preceding-word latency, startup value, 16-bit framing, bit order, sampling edges, select timing, software image, operand interpretation and I/O mapping. The two 125 ns minimum phases can coincide at 4 MHz. Setup and hold start at 50 and 24 ns. M41E changes only the high phase for S3 lot L44. For M55 the operand bytes FF and 02 yield 01FE unsigned versus FFFE signed, visible on the following select.
- **Power.** The fictional supply current maxima already include simultaneous output loading and startup. The leakage footnotes distinguish per-input magnitudes while powered from total leakage at zero supply. Both families preserve high impedance at their declared off-state exposure. Each startup maximum is within the first access wait.

## Manufacturer checks

- [TI SCHS153C, October 2003](https://www.ti.com/lit/ds/symlink/cd74hc157.pdf) lists the M96 SOIC variants on page 1. Page 3 gives the HCT operating range of 4.5 to 5.5 V and separate HC conditions. Page 4 restricts HCT thresholds to the HCT supply range. The thermal note on page 3 does not change the supply minimum.
- [TI SCHS136F, February 2022](https://www.ti.com/lit/ds/symlink/cd74hc85.pdf) identifies the E PDIP variants. Sections 5.2 and 5.4 on pages 4 and 5 separate supply range from discrete HC threshold tests. At 4.5 V the full-temperature columns give 3.15 V minimum high and 1.35 V maximum low. Note 1 sets the input test levels. I did not interpolate to 5.1 V or use HCT limits for HC.
- [TI SCHS176E, July 2022](https://www.ti.com/lit/ds/symlink/cd74hc283.pdf) lists both M96 SOIC parts in the package addendum. Page 1 provides HCT supply and ambient limits. The extracted page 4 operating table lists only HC supply and shows an anomalous temperature unit. Section 5.4 on page 5 gives the HCT low limit of 0.8 V from 4.5 through 5.5 V. Note 2 sets the input test levels. Note 1 concerns supply current.

I checked the manufacturers’ PDF text and order codes. The screenshot requests returned no usable images, so this review provides no independent visual verification of pin drawings.

## Effort and verification

One AI reader spent about 18 minutes from assignment through the saved decision check, including tool waits, before writing these notes. No human review time is claimed. Exact token use and the model effort setting were unavailable. The inputs contained 452 candidate and 448 incumbent rows. The manufacturer check used seven web requests. I used Python standard library comparisons and decimal arithmetic to check repeated rows, guards, grade, identities, statements and manual calculations. I read the saved JSON back, verified all 16 IDs and applicable or excluded row references, checked the absent height row and independently recalculated all 11 numeric witness margins from the inputs. The JSON SHA-256 is `3bfcb8e6e1b00b4b5bec05bbd92f977daf69c213e4fd1941bb5e35fde35d45ee`.
