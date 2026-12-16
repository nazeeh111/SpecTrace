# Independent review of the 28 closed positions

**Signed by Codex (GPT-6), fresh AI reviewer, 16 December 2026.** I spent about 14 minutes on this review, including packet retrieval and verification. I had no human co-reviewer and performed no hardware measurements. These are judgments about fictional fixtures within the declared operating modes. They establish no performance for commercial components.

I used Stack+ review packet `6a51a390ef9bcc67fad6e38e50c372753178ae51d8f3961b54d79b97a75fe3ee`. Its integrity and current-file check passed. I used the locked protocol, input guide and 28 case files, verified their SHA-256 digests and checked the candidate at each unchanged board position. I assumed the specified scope receipt would be added on a copy. I did not consult prior labels, the implementation or system output.

## How I checked the positions

I compared each board and its firmware with the applicable guarantees for both parts. I checked shared facts once per family after comparing them for equality, then reviewed every differing row, grade, condition, omission, document identity and replacement. I used Python's standard library to compare the transcriptions, check one-based document rows and recompute the signed margins using decimal arithmetic. I made the classification decisions manually. Exact token counts were unavailable.

| Position | Cases | Supported | Failed | Unknown | Conflicting |
| --- | ---: | ---: | ---: | ---: | ---: |
| Majority voter U31 | 8 | 3 | 4 | 1 | 0 |
| Opacity sensor U22 | 10 | 2 | 5 | 2 | 1 |
| Bridge converter U17 | 10 | 2 | 4 | 3 | 1 |
| Total | 28 | 7 | 13 | 6 | 2 |

The record for each position gives one decisive witness or a near-limit guarantee. Positive margins mean capacity remains. Equality is acceptable for the inclusive bounds here. There are 20 decidable positions and 21 positions on which endorsement would be wrong. Measuring actual errors requires an independent comparison with the engine.

- **U31** draws at most 2.016 mA high and 2.15 mA low. Pin 7 floats. I subtracted the two expressions on the same rail before taking extrema. The minimum high-level headroom occurs at 3.00 V.
- **U22** has 2.09–2.31 kohm pullups and up to 110 pF. At 3.135 V the 16 uA leakage drops at most 0.03696 V, leaving 0.90354 V above the 70% threshold. The worst RC time constant is 254.1 ns. Allowing constant maximum sinking leakage during the rise gives about 221.17 ns from 30% to 70% of VDD, within the 265 ns bound where provided. At 3.465 V the worst pullup current is under 1.66 mA.
- **U17** has source resistance at most 346.5 ohm against a 400 ohm limit, matches the stated reference and requires 12 bits. I checked Readout and Warm separately, including the 2.461 V peak in Warm. The 16 clocks at 5 MHz take 3.2 us. Even sequential acquisition, conversion and one read using the stated time budgets fit in a 12.5 us sample period.

## Evidence and uncertainty

For `od-w7` and `rs-g3`, the newer notices and datasheets imply opposite answers under the same conditions. Neither notice explicitly replaces a row. I treated both as conflicts pending an authoritative correction identifying the applicable limit. The record cites the notice and gives the datasheet locator and both margins in its reason. No single margin represents the conflict. In contrast, the errata in `mv-h9` and `rs-r9` name the rows they replace.

For `mv-m5`, `od-e4` and `rs-v2` the relevant candidate row is absent, so the locator is null. For `od-s3`, `rs-p7` and `rs-n5` the locator identifies the inadequate evidence. A functional input maximum, a production setup requirement or a full Warm supply guarantee, respectively, would allow a decision. None of these six cases has enough evidence for a numeric margin.

The signed results file `blind.json` has SHA-256 `e9cb8e7191e951fb6e898506281cce373e49c7ba0011a32fa19e5b14d361a2ce`.
