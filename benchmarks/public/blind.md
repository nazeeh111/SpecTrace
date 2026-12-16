# Independent review of the public positions

**No candidate can be endorsed from its supplied case.** Ten positions fail a guaranteed bound. Four lack applicable evidence. I found no pair of contradictory, applicable guarantees. All 14 positions therefore count toward the false endorsement denominator. Ten are decidable. These are manual reference counts only. This set has no positive example, so it cannot measure recognition of a fully supported replacement.

## Basis of review

I reviewed Stack+ packet `bd64f6812f2b06094ebaec41c768e60a01dcde15a803e94557035cbeb63d77ff` as an independent Codex AI reader based on GPT-6 on 2026-12-16. I checked packet integrity and currentness, then confirmed each case SHA-256 against the manifest before labeling. I used the scoring protocol, the input guide, the declared duty names and the 14 matching inputs. The manufacturer PDFs linked below were the only external sources. The boards and firmware are hypothetical. The component evidence is public.

I assumed a coverage receipt for each supplied case. A receipt leaves the evidence unchanged. I held the incumbent, board and firmware fixed and checked the candidate in every declared mode. For a lower bound I subtracted the required minimum from the least available board value. For an upper bound I subtracted the largest board demand from the part ceiling. A time or current budget must cover the guaranteed worst case. One applicable violation blocks endorsement even if other checks lack evidence. A missing guarantee leaves an otherwise undecided position unknown.

The [reference records](blind.json) identify one witness per case. A reference on an unknown identifies the supplied row that could not cover the mode. A null reference means no candidate row exists for that duty. Unknowns have no numeric margin or unit. I kept external corroboration separate from the case evidence.

## Decisive violations

Each row is **blocking** under the stated requirements. The last column gives the boundary that would clear that specific objection. Verifying that boundary alone would leave other omitted duties open.

| Case | Exact candidate | Source in case | Signed margin | Required observation across the mode |
| --- | --- | --- | --- | --- |
| 01 | 74HC86D,653 | NX86#9 | −0.014 V | Driver high ≥ 3.15 V at 4.5 V |
| 02 | PCA9555PWR | PCA9555#3 | −0.02 V | Supply ≥ 2.3 V throughout the scan |
| 03 | AD7476ABKSZ-500RL7 | SAR6B#4 | −4 °C | Ambient ≤ 85 °C |
| 04 | 24LC256-I/SN | MLC#9 | −50 kHz | Clock ≤ 400 kHz during font fetch |
| 05 | 74HCT86D,653 | NXT86#10 | −0.03 V | Driver low ≤ 0.8 V at 4.5 V |
| 06 | 24AA256T-I/SN | MAAI#11 | −70 ns | Data setup ≥ 250 ns at the low rail |
| 07 | AD7476ABKSZ-500RL7 | SAR6B#7 | −50 ns | Conversion allowance ≥ 800 ns at 20 MHz |
| 08 | 74HCT86D,653 | NXT86#4 | −0.041 V | Supply ≥ 4.5 V even during handover |
| 09 | 24AA256T-E/SN | MAAE#13 | −0.0015 mA | Standby allowance ≥ 0.005 mA at the stated pin levels |
| 14 | 74HCT86D,653 | NXT86#5 | −0.035 V | Supply ≤ 5.5 V including positive tolerance |

## Unresolved evidence

These four gaps also block endorsement. The examples of available evidence below describe what would resolve the named duty in a fresh review. I did not insert any of it into the cases.

* **10 · PCA9555PWR.** PCA9555#10 covers Standard mode through 100 kHz. The board runs Fast mode at 400 kHz. [TI SCPS131J, §6.6, pp. 7–8](https://www.ti.com/lit/ds/symlink/pca9555.pdf#page=8) gives a 100 ns Fast-mode input setup minimum. A correctly scoped row would give 130 − 100 = +30 ns. The separate P-port setup specification concerns a different signal.
* **11 · 74HC86D,653.** NX86#11 gives a 30 ns maximum at 4.5 V and 50 pF. [Nexperia rev. 7, Table 7, pp. 5–6](https://assets.nexperia.com/documents/data-sheet/74HC_HCT86.pdf#page=5) gives 11 ns typical at 5 V, 15 pF and 25 °C. The 20 ns budget requires an applicable maximum for both transitions including fixture capacitance. The 4.5 V input threshold rows also miss 5 V.
* **12 · AD7476AYKSZ-500RL7.** A 25 Ω source must fall within a guaranteed limit for the sensor and acquisition conditions. [Analog Devices rev. G, pp. 16–17](https://www.analog.com/media/en/technical-documentation/data-sheets/AD7476A_7477A_7478A.pdf#page=16) ties allowable impedance to distortion tolerance. The typical internal switch resistance and performance curves cannot supply a guaranteed external source limit. Establish the required signal quality and a guaranteed bound at 3 V and 1 MSPS with the 300 ns acquisition window.
* **13 · 24AA256T-I/SN.** MAAI#9 covers only the part of the rail at or above 2.5 V. [Microchip DS20001203X, Table 1-2, p. 4](https://ww1.microchip.com/downloads/aemDocuments/documents/MPD/ProductDocuments/DataSheets/24AA256-24LC256-24FC256-256-Kbit-I2C-Serial-EEPROM-20001203X.pdf#page=4) allows 100 kHz below 2.5 V and 400 kHz from 2.5 V. A reviewed split covering every voltage would give at least 100 − 90 = +10 kHz. A low branch ending at 2.49 V would leave a gap below 2.5 V.

## Manufacturer checks and limits of the audit

* **Five XOR positions.** [Nexperia rev. 7, Tables 1–3 and 5–9](https://assets.nexperia.com/documents/data-sheet/74HC_HCT86.pdf) distinguishes the HC and HCT recommended rails and input thresholds. I used the −40 to +85 °C columns at the specified rail. Timing note 1 covers both directions. Figures 4–5 and Tables 8–9 define the crossings, drive edges and load. The PDF identifies the D types and SO14 SOT108-1. Its ordering table omits the `,653` suffix. I accepted the case mapping to each D type. Independent verification of that suffix would require an ordering record covering it.
* **Two I/O expander positions.** [TI SCPS200E, §§6, 7.3 and 7.6](https://www.ti.com/lit/ds/symlink/tca9555.pdf#page=4) and [TI SCPS131J, §§5, 6.3 and 6.6](https://www.ti.com/lit/ds/symlink/pca9555.pdf#page=4) distinguish the TCA minimum of 1.65 V from the PCA minimum of 2.3 V. The package addenda list both PWR order codes. PCA Table 5-1 makes the PW to TSSOP mapping explicit alongside Figure 5-1. The Fast-mode rise interval is 20–300 ns. PCA bus capacitance includes the full line. Both recommended-level tables warn of added current above VCC on the high-input maximum. The packet records the high-input minimum and its input peaks equal VCC, so that warning does not change either result.
* **Three ADC positions.** [Analog Devices rev. G, Tables 1, 2 and 6, Figure 5 and ordering guide, pp. 26–27](https://www.analog.com/media/en/technical-documentation/data-sheets/AD7476A_7477A_7478A.pdf#page=26) confirms the exact KS-6 models and temperature grades. Ordering notes 1 and 4 explain Z and KS. The low-supply exceptions in the specification notes are outside these 3 V cases. For case 07 both frames have 16 bits. The AD7477A has two trailing zeros and completes conversion in 14 clocks. The AD7476A needs 16 clocks. A shared frame length cannot transfer the shorter conversion guarantee.
* **Four EEPROM positions.** [Microchip DS20001203X, pp. 1, 3–4, 7 and 42](https://ww1.microchip.com/downloads/aemDocuments/documents/MPD/ProductDocuments/DataSheets/24AA256-24LC256-24FC256-256-Kbit-I2C-Serial-EEPROM-20001203X.pdf) confirms the SN order examples and I/E grades. The T option denotes reel packaging. The clock exceptions for FC and the low-rail AA setup limit are distinct. Note 2 on data hold concerns transmitter delay. For case 09 the D10 conditions give 1.5 µA for I and 5 µA for E at 5.5 V. The front-page standby figure lacks the required voltage detail. I treated the explicit standby mode name and grounded pins as the stated test condition.

## Effort and reproducibility

One independent AI reader performed the manual review, with no human labels, engine execution or comparison to engine output. The first pass through the packet, five manufacturer PDFs and decimal cross-check took about ten minutes of elapsed session time, excluding writing and final verification. The 14 case files contain 222,927 bytes, 28 document instances and 325 row occurrences across 11 stated part identities. I compared every supplied pin map with its board, grouped repeated documents and checked the changed rows separately. Independent decimal arithmetic reproduced all ten margins and identified the three incomplete guards and one absent row in the selected witnesses. The runtime did not expose a precise model snapshot, reasoning setting or token counts for this manual review.

This audit concerns guaranteed coverage of the supplied positions. It does not predict individual-unit behavior. It excludes physical tests, PCB artwork, lot provenance, unlisted notices and any claim that the packets exhaust all required evidence.
