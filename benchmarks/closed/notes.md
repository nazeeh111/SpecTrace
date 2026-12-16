# Closed substitution challenge

## Scope and provenance

An independent Codex AI reviewer in the GPT-6 family authored the fictional specifications and the first manual reference set. No human review is claimed. Authoring and verification ran on 2026-12-16 from 09:17:47 to 09:32:03 UTC, or 14 minutes 16 seconds of elapsed time including tool latency. The session did not expose a reliable token count or a more specific model deployment identifier. The time excludes subsequent blind review, scoring and preparation of this note.

The only project source was the five-file schema and requirements packet `4c98e7a184f30f6acac6a1ada3e147efa5b448f50d976b480ad423bbf62e4eda`. Its current-file verification returned no stale paths. The supplied example established the input shape. The three boards, device identities, operating limits and source rows here are original. No engine, engine tests, prior runs, external component specifications or other reviewers' answers informed the references.

All 28 positions are synthetic and public. No vendor participation, laboratory test or physical qualification is implied. The observable outcome is documented support for a substitution with one board position and its firmware unchanged. Each family uses one fixed incumbent and one board with two allowed joint modes. Each proposed ordering option is distinct.

| Synthetic family | Position | Count |
| --- | --- | ---: |
| QUOINFIELD RS12 and RS15 | U17, SPI bridge converter | 10 |
| FENNLOW OD50 and OD58 | U22, passive I²C opacity sensor | 10 |
| MILLARC MV03 and MV07 | U31, three-input majority voter | 8 |

## Reading the sources

Each case embeds its own complete source inventory. Each `fixture:closed/` identifier names the original table carried by that document, including its printed page, table name, numbered rows, column, conditions and notes. Dates and revisions belong to the fictional sources. The final identity fields encode package, stepping and lot. A source for a sibling option has no authority over the offered option. A later notice has no automatic priority. An explicit correction replaces just the cited row.

Board data are stipulations of the exercise. The two modes exhaust allowed powered states. The fixed boot, first-access and power-off fields apply to each mode. Power-off limits assume VDD at zero. The peak values include input excursions. Current quantities are positive magnitudes. Each mode admits the full Cartesian product of its independent intervals, including endpoints. Every expression referencing `vdd` shares that same instantaneous rail. Unsupported portions of a mode cannot be filled by interpolation.

- U17 has one external reference and a single active converter on the serial lines. One 80 ksps period gives 12.5 µs. The scheduled acquisition, conversion and two 16-clock reads at 5 MHz use 1.8 + 3.8 + 6.4 = 12.0 µs. Reading the same result twice matters. Digital interface and analog-input limits are separate.
- U22 has a single controller, no arbitration and two equivalent short passive lines. The controller requires stretching. The 16 µA sinking leakage bound includes both endpoints on the worst line. The 110 pF ceiling includes all pins and traces. The pull-ups range from 2090 through 2310 ohms. At 3.135 V the worst final high is 3.09804 V. Using a constant leakage sink and the 30% and 70% supply crossings gives about 221.17 ns at maximum R and C. Even adding the leakage magnitude to 3.465 V divided by 2090 ohms gives less than 1.674 mA. The controller imposes no tighter edge or capacitance ceiling than the declared device limits. The separate loaded input bounds also apply.
- U31 selects the majority of three independent digital votes. VALID controls the output. The unused package pad floats. The receiving input tracks the same supply as the voter. The high load reaches 2.016 mA and the low load reaches 2.150 mA. The stated load bounds include the attached network.

## Review procedure

The reviewer chose each result, decisive requirement, controlling source and signed headroom by hand before packing the JSON. A temporary standard-library script expanded repeated source tables and resolved numbered row references. Separate checks covered the schema field sets, document and row identity, all 16 numerical witness calculations with decimal arithmetic, and the passive bus bounds. A second read of the stored bytes verified all 29 file hashes, 36 distinct dated documents and 2085 source row occurrences across the 28 standalone inputs.

Give a blind reviewer only `cases/` and the declared contract. The `reviews` objects are intentionally empty pending named scope review. `manual.json` contains separate first-review references. A locator is the document ID followed by # and a one-based row number. A missing locator means the exact ordering identity lacks that row. For conflicting limits, the locator and the reason together identify both rows. For a correction, the reason identifies the old row. Numeric margins are in the duty's canonical units. Missing numeric fields are null.

The inputs and references were hashed before any results were available to the reviewer. To check the frozen files from this directory, run `shasum -a 256 -c SHA256SUMS`.
