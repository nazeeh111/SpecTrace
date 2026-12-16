# First independent reading

An AI reader (Codex, GPT-6) designed the inputs and calculated the references by hand from the supplied duty definitions. No human review, bench measurement or application run is claimed. The only project material read was in the verified Stack+ packet `9153474535644c2837406419036d32b9f4270a9d50b35fe4824cdad43970fb48`. It contained the two protocols, input guide, duty list and sync format example. Manufacturer references appear below. I had no evaluator output or earlier reference sets.

Each decision concerns substitution at the named position with the same board, modes and firmware. The index in the following tables is the numeric suffix of `stationNN`. There are 16 records at 15 distinct board positions. Records 01 and 09 capture the same position before and after a correction. Keep both in the assessment. All inputs have public privacy and empty reviews. The decisions concern the technical duties, with document coverage reviewed separately. No input carries its own authorization.

There are 12 fictional records across two functions and four public records across three functions. The first reading has five supported, seven failed, three unknown and one conflicting. Twelve decisions have a definite answer and eleven cannot be endorsed. These counts describe the references alone.

## Rules for reading the evidence

A supported decision requires every specified duty in every permitted mode. A negative signed margin or an unambiguous incompatible categorical value fails the candidate even if separate duties are unknown. An uncovered range stays unknown. Contradictory statements of equal standing remain conflicting. The reference identifies the second disputed statement and names both in the reason. For a gap in coverage it identifies the partial bound when one exists. An absent row has no locator.

For a lower requirement I subtracted the part value from the board value. For an upper requirement I subtracted the board value from the part value. I minimized each difference over feasible joint modes. A shared VDD occurs once in that calculation. The only equality witness is an inclusive frequency bound. No categorical result has a numeric margin.

## Fictional contracts

`fixture:strand/` identifies original specifications embedded in these inputs. The ordering code identifies the fictional device, package, stepping S and lot L. The FD-10 parts select one of four lines using two address bits. The FM-6 parts exchange two packed operands and the preceding product in one SPI frame. The controller presents stable inputs and leaves selection inactive during startup. Each off-state test uses VDD at zero and the stated exposure and total leakage allowance. Loads and timing include every applicable output. The on-state rail and ambient ranges are exactly the two joint modes in each input. No extra operating mode, board adaptation or unlisted source is assumed.

Each fictional incumbent satisfies every listed duty. The following tables label every candidate duty as supported except for the explicit departures in the position ledger. Numeric entries are signed worst margins of the underlying specifications **before** the ledger substitutions. D means decoder and M means multiplier. The two columns for each function are incumbent and ordinary candidate values. A missing row receives no value from this table.

| Duty and unit | D21 | D candidate | M20 | M candidate |
| --- | ---: | ---: | ---: | ---: |
| height_max, mm | 0.25 | 0.15 | 0.25 | 0.15 |
| vdd_min, V | 0.35 | 0.15 | 0.3 | 0.15 |
| vdd_max, V | 0.2 | 0.1 | 0.25 | 0.15 |
| temp_min, C | 25 | 10 | 15 | 10 |
| temp_max, C | 25 | 10 | 10 | 10 |
| icc_max, mA | 10 | 8 | 4 | 2 |
| vih, V | 0.615 | 0.4625 | 0.4 | 0.2 |
| vil, V | 0.33 | 0.33 | 0.43 | 0.28 |
| input_max, V | 0.3 | 0.1 | 0.45 | 0.25 |
| iih_max, mA | 0.14 | 0.13 | 0.063 | 0.05 |
| iil_max, mA | 0.11 | 0.10 | 0.048 | 0.035 |
| rate_max, kHz | 4000 | 3000 | 2000 | 1000 |
| startup_max, ns | 120000 | 80000 | 65000 | 40000 |
| off_input_max, V | 0.5 | 0.1 | 0.6 | 0.2 |
| ioff_max, mA | 0.030 | 0.020 | 0.022 | 0.015 |
| voh, V | 0.125 | 0.095 | 0.35 | 0.3 |
| vol, V | 0.26 | 0.16 | 0.20 | 0.12 |
| ioh_test, mA | 1.29 | 0.79 | 1.2 | 0.8 |
| iol_test, mA | 0.96 | 0.46 | 0.75 | 0.35 |
| cl_max, pF | 10 | 5 | 15 | 10 |
| delay_max, ns | 6 | 2 | 20 | 13 |
| setup_min, ns | — | — | 28 | 10 |
| hold_min, ns | — | — | 14 | 4 |
| sck_high_min, ns | — | — | 40 | 15 |
| sck_low_min, ns | — | — | 40 | 10 |

The decoder loads reach 1.21 and 1.54 mA after the 10% tolerances. Its input high margin is smallest at 3.05 V because the driver follows VDD minus 0.30 V while the candidate needs 0.75 VDD. The same rail minimizes output headroom over a 0.90 VDD receiver. On the SPI boards the lowest rail is 2.9 V. The shortest high and low clock phases are each 125 ns, which together permit at most 4 MHz.

| Profile | Duties supported by direct comparison unless changed below |
| --- | --- |
| Both | footprint, pins, drive, protocol, boot, off_state |
| Decoder | function, enable, polarity |
| SPI product unit | edge, word, bit_order, transfer_mode, spi_mode, cs, image, config_words, io_map |

I compared each pad role including the decoder's unconnected fourth pad. The board drives EN low to activate the decoder, which asserts the selected line high. The SPI controller uses the same image, select timing, bit order and pin assignments for both devices at a position. First response is zero. A signed frame writes X then Y, and a later frame reads their exact product. For instance, 0xFF times 0x02 yields 0xFFFE in signed operation and 0x01FE in unsigned operation.

### Position ledger

| Record | Decision | Duty and evidence | Derivation or missing observation |
| --- | --- | --- | --- |
| 01 | supported | voh, D33#22 | 0.10 × 3.05 − 0.300 = 0.005 V. |
| 02 | supported | setup_min, M28#28 | 50 − 49.75 = 0.25 ns. |
| 04 | failed | iil_max, D38#13 | 0.130 − 0.135 = −0.005 mA. |
| 05 | failed | sck_high_min, M41E#1 | The correction replaces M41#33. 125 − 126 = −1 ns. |
| 06 | unknown | height_max, no row | A guaranteed FD-10 height for this exact D42 lot is needed to compare with 1.4 mm. |
| 08 | unknown | hold_min, M49#29 | Desk has 4 ns headroom. Dock needs a guaranteed minimum hold requirement through 3.35 V. The row ends at 3.3 V. |
| 09 | failed | voh, D33E#1 | Only the new correction changes the technical evidence from 01. It replaces D33#22. 0.10 × 3.05 − 0.315 = −0.010 V. |
| 10 | failed | config_words, M55#39 | The operands are unsigned on M55. Negative operands in the unchanged image require signed arithmetic. |
| 11 | conflicting | enable, D51#29 and D51P#1 | Both sources apply in full. One specifies active-low, the other active-high. An authoritative pin definition superseding the disagreement would resolve it. |
| 12 | supported | ioff_max, M62#21 | 0.040 − 0.039 = 0.001 mA with 3.4 V exposure within the 3.6 V limit. |
| 14 | supported | delay_max, D59#27 and D59#31 | Panel leaves 0.15 ns and Rack leaves 0.1 ns. D59#32 needs the lower rail and at least 60 C together, absent in both modes. |
| 15 | supported | rate_max, M67#16 | 4000 − 4000 = 0 kHz. The frequency limit permits equality. |

## Commercial excerpts on assumed boards

The board designs are original test assumptions. DRV presents the data and control levels, READ samples the outputs, and REG and C2 supply the selected package. The controller holds the mux disabled at startup, initializes the comparator for equality or initializes the adder with zero inputs. The comparator's cascade inputs are driven by DRV. Each test uses the specified loaded levels, a 250 kHz update rate, a 2 ms startup wait and the ambient interval −10 through 65 C. In 07 and 13 a calibrated rail of exactly 4.5 V is a deliberate hypothetical condition. In 16 the rail varies continuously. Pin names, traces, footprints and boot behavior on these boards are requirements. No device pinout or mechanical approval is inferred from them.

The `TI-` prefix identifies Texas Instruments. The remaining code is the ordering identity. No stepping or lot restriction is claimed for the cited limits. Each document ID uses the TI document code and a series suffix to isolate one device's extract. Two extracts from one publication are one source of evidence. The date in each input is the electrical revision date. Package addenda establish the suffixes only. No purchasing or lifecycle recommendation follows.

| Records | Incumbent → candidate | Source and operating evidence |
| --- | --- | --- |
| 03 | CD74HC157M96 → CD74HCT157M96, SOIC | [TI SCHS153C](https://www.ti.com/lit/ds/symlink/cd74hc157.pdf), October 2003. Page 1 lists the identities. Page 3 gives operating conditions and HC thresholds. Page 4 gives HCT thresholds. |
| 07, 16 | CD74HCT85E → CD74HC85E, PDIP | [TI SCHS136F](https://www.ti.com/lit/ds/symlink/cd74hc85.pdf), February 2022. Page 1 identifies the E packages. Page 4 §5.2 gives operating conditions, and page 5 §5.4 gives thresholds. |
| 13 | CD74HC283M96 → CD74HCT283M96, SOIC | [TI SCHS176E](https://www.ti.com/lit/ds/symlink/cd74hc283.pdf), July 2022. See the package option addendum for M96. Page 1 states the HCT operating interval and ambient interval. Page 4 §5.2 gives the HC supply and input ceiling. Page 5 §5.4 gives thresholds. |

For the adder I used page 1 for temperature because the unit printed beside TA in the extracted §5.2 table is inconsistent. The HCT supply interval is stated on page 1. All three threshold extracts use the −55 to 125 C column. The HC threshold row is specific to 4.5 V and the HCT row spans 4.5 through 5.5 V. No interpolation or substitution of stress ratings enters a decision. A failure concerns the stated guarantee, without predicting a particular unit's physical response.

### Public duty ledger

Only seven device bounds per part were transcribed. The table labels all seven for each part. A nonnegative value is supported for that individual comparison and a negative one is failed. The three common margins in every row are temp_min = 45 C, temp_max = 60 C and input_max = 0 V because the input ceiling and peak share VDD. An out-of-range supply remains a failure regardless of the arithmetic of other duties.

| Record | Part | vdd_min, V | vdd_max, V | vih, V | vil, V |
| --- | --- | ---: | ---: | ---: | ---: |
| 03 | HC incumbent | 1.2 | 2.6 | unknown | unknown |
| 03 | HCT candidate | −1.3 | 2.1 | unknown | unknown |
| 07 | HCT incumbent | 0 | 1.0 | 1.1 | 0.5 |
| 07 | HC candidate | 2.5 | 1.5 | −0.05 | 1.05 |
| 13 | HC incumbent | 2.5 | 1.5 | 0.25 | 0.5 |
| 13 | HCT candidate | 0 | 1.0 | 1.4 | −0.05 |
| 16 | HCT incumbent | 0 | 0.4 | 1.95 | 0.5 |
| 16 | HC candidate | 2.5 | 0.9 | unknown | unknown |

For every commercial incumbent and candidate the other 23 duties are **unknown** on the supplied excerpts. They are footprint, pins, height_max, icc_max, iih_max, iil_max, drive, protocol, rate_max, boot, startup_max, off_state, off_input_max, ioff_max, voh, vol, ioh_test, iol_test, cl_max, delay_max, function, enable and polarity. A missing extract says nothing about what may be available elsewhere. No commercial device has a complete positive case.

* **03 fails** at SCHS153C-HCT#1. The minimum rail is 3.2 V and HCT needs at least 4.5 V.
* **07 fails** at SCHS136F-HC#6. The high level is guaranteed only to 3.10 V against 3.15 V required at the stated rail.
* **13 fails** at SCHS176E-HCT#7. The 850 mV low can exceed the 800 mV limit.
* **16 stays unknown** at SCHS136F-HC#6. A guarantee spanning the actual 4.5 to 5.1 V rail is needed for both thresholds, alongside evidence for the 23 omitted duties. Applying the exact-point value outside its scope cannot resolve them.

## Effort and freeze

The first reader spent about 21 minutes from assignment to writing and verifying the frozen case and reference bytes on 16 December 2026, 15:34 to 15:55 UTC. The duty ledger and final structural checks brought the elapsed time to about 26 minutes, including tool waits. This is AI elapsed time. Human labor, model token counts and compute time were not measured here.

The arithmetic and classifications were manual. Python's standard library serialized the repeated structures and checked field ownership, pad numbering, peer uniqueness, citation locators, correction links, review emptiness, file contents and hashes. The comparison did not execute any project code. The neutral packet passed a second current-file integrity check. The inputs and first reading were frozen before the separate reading or any scoring results were available to this reader.

SHA-256 values below apply to the original UTF-8 bytes, including the trailing newline. Paths are relative to this note.

```text
97862ceb79fc181b4059c586f05472e3499c4273282de05a4cece4b0bcb769fa  cases/station01.json
841b9d5b298f9faff04590de6f2fe8536ad1779cbaaf2b6ae10e846d5e914728  cases/station02.json
f6deb5a0bbd83b744940b8f3e5c57d34d41245538718ceed82591eb3a49a449b  cases/station03.json
5a5bdfaa5662f818b3568d9b9a1099fa181dc42ef5fdbc45fd0ad549c40ecff1  cases/station04.json
49aa8c893a080727b28f2f04f53246f7f9094d60350a542456cb426b133cd018  cases/station05.json
6b61e966f0cbbb9d06fa40e188bd1da38e2fb04b30344618c2c3e9555ab753c2  cases/station06.json
8e21fe53406831d2ae915786c2319eae53b676d402aff250e7cedd54625da18f  cases/station07.json
04af7f55ea0d207c977a95d8b6cfeeec26cc382e763e181e0c6595f38a643188  cases/station08.json
95800454eba32876c59fdf2fa7c404b5fb6dfce7f64a33d2fa68d761b8bbbe7a  cases/station09.json
d44a1d6d6581665ea2f598dcf3ae579930b708a206a8025b4d7adcc7932f0e44  cases/station10.json
be4874b857608866be9e0ae5ede4f6e040f54e2091152eae84a714d10e9c3df7  cases/station11.json
a723654e75dc6ab5e174efe1ea76e4ee5d4f7a181ff86cf74325928f820f44f1  cases/station12.json
30c8d44ced84440cf7041e7761c7a10e3901b8a9e7744df3bdc272a5d7d92fa3  cases/station13.json
709541af2dfce4772ffa87f89e387512c097a97f071da0b3c5f98bf8ec2da94c  cases/station14.json
1090fe054aef2f2b1dcbe3226a8c62a84d38b95e858a54ce517690b44073aaf7  cases/station15.json
d0d9263624e01228ce2f44ad6cd669d0a8ae85f14e27cf6bd87f2c074045086c  cases/station16.json
03b6e057e0cfc7349cf4bdfa82e0c5b3e6b71ccabe0e0f22c1a99a626054aeff  manual.json
```
