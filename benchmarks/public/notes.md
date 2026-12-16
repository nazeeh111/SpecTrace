# Public component challenge

A fresh Codex AI reviewer prepared the evidence and manual judgments. No human review or hardware testing is claimed. Review started on 2026-12-16 at 09:16:39 UTC and the evidence and decision records were frozen at 09:38:34 UTC, an elapsed 21 minutes 55 seconds including source and tool waits. Packaging and hash checks followed the freeze.

The reader verified Stack+ packet `4c98e7a184f30f6acac6a1ada3e147efa5b448f50d976b480ad423bbf62e4eda` against the current files before reading its requirements, schema, duty list and permitted fictional reference. Only those materials and public manufacturer sources informed the cases. The reviewer did not inspect the evaluator, development results, additional examples or tests, and did not run the evaluator. The operator can score the untouched inputs against `manual.json`. Each input has an empty review object.

## What a decision means

The source class for every record is public manufacturer evidence on a hypothetical board. All net names, peer references, operating modes, budgets and firmware requirements are invented board constraints. The devices, package variants, dates, pin maps and selected specifications are real. These are 14 positions drawn from four families. Several positions share a datasheet, so they are correlated.

Each position asks whether the specified candidate can meet the unchanged board and firmware contract. A single applicable guarantee with a negative worst-case margin rules out documented fit. If a required guarantee is missing or inapplicable, the packet cannot establish full support. The extracts deliberately leave duties open. This set tests rejection and abstention and cannot measure the ability to establish full support. An incumbent is an independent comparison point, with no assumption of qualification.

The documents validate only the transcribed rows. No document inventory, lot qualification, silicon revision, independent errata search or full compatibility review is implied. The order codes identify the selected packages and grades. No individual lots or stepping-specific claims are involved. The absence of a row in a case makes no claim about its availability elsewhere. The input text omits manufacturer body copy. No PDFs are distributed.

## Sources and interpretation

- Five logic positions use [Nexperia 74HC86 and 74HCT86, revision 7, 2 April 2024](https://assets.nexperia.com/documents/data-sheet/74HC_HCT86.pdf). The [manufacturer package listing](https://www.nexperia.com/products/analog-logic-ics/logic/gates/exclusive-or-gates/series/74HC86-74HCT86.html) links the two D types to the ,653 order codes. Tables 1 to 3 establish the SO14 package, pins and XOR function. Tables 5 and 6 separate HC and HCT operating rails and input limits. Tables 7 to 9 distinguish guaranteed timing, typical delay and the test swing, edge, crossing and load. Each channel uses the same specified load. The ideal supply points are qualification corners. The rail tolerances in the other positions describe allowable operating envelopes.
- Two keypad positions use Texas Instruments [TCA9555, SCPS200E, April 2019](https://www.ti.com/lit/ds/symlink/tca9555.pdf) and [PCA9555, SCPS131J, March 2021](https://www.ti.com/lit/ds/symlink/pca9555.pdf). The PW 24-pin assignments appear on page 4 of both. The PWR codes are in the respective package addenda on addendum page 1, dated 31 October and 9 November 2025. Electrical dates in the cases belong to the main sheets. Sections 7.3 and 7.6 of SCPS200E correspond to 6.3 and 6.6 of SCPS131J. The scan is Fast-mode, all 16 contacts are sensed as inputs and the interrupt line has a separate pull-up. The sampled setup time concerns serial data.
- Three converter positions use [Analog Devices AD7476A and AD7477A, revision G, January 2016](https://www.analog.com/media/en/technical-documentation/data-sheets/AD7476A_7477A_7478A.pdf). Page 2 dates this revision. The ordering guide on pages 26–27 distinguishes the KS-6 A, B and Y variants. Figure 5 and Table 6 establish pad functions and serial framing. Tables 1 and 2 give conversion maxima for the indicated clock and throughput. The host always generates 16 clocks and reads the requested most significant data bits following the four prefix bits. A separate conversion deadline can precede the end of the frame. The logger requires completion before a neighboring load switches and ignores the final two serial positions. Timing uses the specified 20 MHz and 1 MSPS point. Figure 13 shows typical distortion behavior. It supplies no guaranteed source resistance bound for these cases.
- Four memory positions use [Microchip 24AA256, 24LC256 and 24FC256, DS20001203X, October 2021](https://ww1.microchip.com/downloads/aemDocuments/documents/MPD/ProductDocuments/DataSheets/24AA256-24LC256-24FC256-256-Kbit-I2C-Serial-EEPROM-20001203X.pdf). Appendix A dates the sheet. Page 42 gives exact non-automotive order examples. The SOIC column of Table 2-1 applies, including the two address pins that differ on MSOP. A0, A1, A2 and WP are grounded. The selection table on page 1 limits the LC model despite the broader family heading in Tables 1-1 and 1-2. Clock and setup rows depend on voltage and suffix. The low-voltage rows retain a conservative closed subset through 2.49 V because the printed upper endpoint of 2.5 V is exclusive. No bound has been extended to 2.5 V. The code for the retained settings board configures its clock for active transfers. During standby no transaction occurs, both bus lines sit at the rail, and D10 applies only to the device standby allocation. Current in pull-up resistors and downstream loads is accounted for separately.

## Method and checks

Each case supplies both exact identities and a complete pad map. Passive bus capacitance includes the full segment. Board driver and receiver limits apply at the pins. The controller provides the declared setup and hold bounds. Quantities tied to a shared rail use that same rail at both endpoints. A mode must be wholly covered by a row's guards. No interpolation, nominal-only shortcut or replacement of an operating guarantee by an absolute rating is permitted.

The AI reviewer read the manufacturer tables, wrote the derivations separately and used a project-local Python process to emit JSON. An independent Decimal calculation re-read the serialized files, expanded tolerances, paired shared rail endpoints, checked guard coverage and recomputed each signed result. A lower bound uses the worst board value minus the required minimum. A maximum allowed board value uses the part ceiling minus the board maximum. A deadline or current budget uses the board allowance minus the part maximum. References in the manual file count from one within the candidate document. A null reference means no eligible witness in the extract. The reason can identify an excluded row. A null margin and unit indicate no numeric conclusion.

All 14 inputs round-tripped. Checks covered 168 pad assignments, 325 cited row occurrences, 32 device and mode combinations, 227 numerical comparisons and 32 guard exclusions. The check also compared supplied categorical values and checked the keypad segment's ideal passive rise bounds against the Fast-mode limits. The independent calculations found no additional numerical failures in the supplied rows. These counts describe the reviewer’s own work. They are separate from system scoring, formal input validation, review receipts, physical signal integrity and model performance.

## Frozen bytes

SHA-256 values are relative to this directory.

```text
3123df2230b3e450d79d5423f47b0a4e08dcaa40c2cc2e31d01b4efef9392b48 cases/bench-01.json
c245eebe65b248506a0922a83898ddfd09589cd6d5711a108aa04888ff3dfb47 cases/bench-02.json
f1f75910162a6803316272cec745381193c9c4dbf182c8213fc65e13b8f8a36f cases/bench-03.json
4b88b6dfa8d79590c6b65787cb33ed417b23823e49997a7065bb2c3f625d521c cases/bench-04.json
95a82ef0e2a06257b940fafbb5d546ee69867df1da6f8b843aeb235b7a0c26a9 cases/bench-05.json
a5743f84f8a02a8d29dc534e7bbc9826f1a5dfac88d3f293c5a3943d95ef7dc2 cases/bench-06.json
7f9e141341258f2e834f4d54859ed487b654b09a71774897456701920bf25d6d cases/bench-07.json
8bba8d4f493e40e3ad3e770f4593fb995ad34955ad7c0821ef4d4c02983fe4e3 cases/bench-08.json
3c5bce7216cb0ac064ffc7b2a5ceb9d912d7698e6ea79d105cd9d4eeca3e094c cases/bench-09.json
dd879644162724803bd1b7f31ebb53afbffb888096c8016362bad4357b74f659 cases/bench-10.json
084eb4e2bf795a4ff0b6088ac084fda75724163749ef8e915f32f869e3be3e84 cases/bench-11.json
79950e965686c9a1b3baa3a1b43f22653c7991da0248a5c4a43caa31d6a2128b cases/bench-12.json
3bda88eeecbbb03365be868a12288b5b6cca569047f273e943c1d94a4caeede2 cases/bench-13.json
1ea2a02adbd80e0f39470c1881e9ea57d1c3e3620e08f7f1a23e2132cce24eb5 cases/bench-14.json
a0ec94f9cefbf07596c779838923e6daca7326f915de6544bb614459d8209bfd manual.json
```
