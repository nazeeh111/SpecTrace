# Confirmation set, first reading

This is the second prospective challenge. Give the independent reader only the unlabelled positions and the neutral requirements. Keep the [first reference list](manual.json) separate until both readings are fixed.

The author was an AI reviewer. I checked Stack+ packet `2527acc82e5b276460248f4630432f6d8b0dee2c87de0129aef5b17f5babdc98` against the current files before work and on resumption. I used its requirements, profile definitions, input guide and formatting example, plus the manufacturer publications linked below. I had no evaluator results, implementation, previous challenge cases or reference labels.

The 18 cases span four functions. Each case asks whether the candidate can replace the incumbent at one unchanged position. A missing incumbent guarantee remains a gap in the incumbent review. It cannot grant a candidate a higher limit. The case inventory is local to that position. A validated extract records the reviewed rows only. All input review maps are empty.

## Scope of the board assumptions

| Family | Positions | Electrical and firmware scope |
| --- | --- | --- |
| TallyPort TP16 counter | 01, 06, 09, 12, 16 | Fictional SPI target. One MCU selects one counter. The event source stays quiet during configuration. A selected frame returns a snapshot without clearing the count. |
| CheckBay C16 CRC | 04, 08, 14, 18 | Fictional I²C arithmetic peripheral. A single controller writes one block and reads the result. All pins and stubs count toward each line load. |
| TI 1G79 D flip-flop | 02, 07, 11, 15 | Public limits on assumed boards. One D input, one clock and an unshared Q. The receiver ignores Q until the first valid clock. |
| Maxim DS1307 and DS1338 RTC | 03, 05, 10, 13, 17 | Public limits on assumed boards. A single controller reads the seven calendar bytes after battery-backed resume. |

The two fictional families are closed specifications. Their numbered T and C tables are the primary contracts embedded in each JSON file. Each applies to its stated suffix, stepping and lot. A correction identifies the exact row it replaces. A separate notice without a replacement link carries no implied precedence. The externally visible functions and startup sequences are restricted to the operations in the case. The input and load intervals include adverse tolerances. All current allowances for exposed pins are per pin. The supply budget is for the whole device.

For the SPI fixtures, setup and hold at MOSI include controller jitter. The output deadline includes receiver setup and board routing. For the CRC fixtures, the pullups follow the active rail. A separate retained source may expose the bus when the target is off. Both powered modes use one passive resistor per line. At 3.10 V, 2222 Ω, 140 pF and 6 µA sinking leakage, the final high is 3.086668 V. The time between 30% and 70% of the rail is about 266.15 ns from the single-pole response. This check uses the total high-state leakage, with no active rise accelerator.

## Manufacturer evidence

The following PDFs were read on 2026-12-16. The part identities use the exact order codes in those editions. The source rows do not identify a purchased lot or provide lot-specific silicon assurances. The boards, tolerances, load fixtures, timing allocations and firmware are assumptions for this exercise. The public extracts are deliberately partial. They cannot provide a complete positive qualification for either real family.

- [Texas Instruments SN74AUP1G79, SCES592I, September 2017](https://www.ti.com/lit/ds/sces592i/sces592i.pdf) identifies SN74AUP1G79DBVR in the 7 October 2025 package addendum, page 1. See the DBV pin list on page 3, §6.3 on page 5, §6.6 on page 7, §6.7 on page 8, §6.10 on page 10 and Figure 3 on page 13. Pages 15–16 describe drive, isolation and function.
- [Texas Instruments SN74LVC1G79, SCES220V, August 2026](https://www.ti.com/lit/ds/symlink/sn74lvc1g79.pdf) identifies SN74LVC1G79DBVR in the 15 July 2026 package addendum, page 1. See the DBV pin list on page 3, §5.3 on page 5 and §§7.1–7.4 on pages 11–12. The function table uses Y for the output that the pin list calls Q. Check the revision when following this publisher link.
- [Maxim Integrated DS1307, revision 3/15](https://www.analog.com/media/en/technical-documentation/data-sheets/DS1307.pdf) identifies DS1307ZN+ on page 1. The operating and active-current limits are on page 2. Bus timing, capacitance and notes 1–7 are on page 3. Page 6 gives the pin map, page 7 the crystal data and page 8 the calendar fields. Pages 11–13 define byte order, addressing, the pointer and reads.
- [Maxim Integrated DS1338, 19-6019 revision 4/15](https://www.analog.com/media/en/technical-documentation/data-sheets/ds1338-ds1338z.pdf) identifies DS1338Z-33+ on page 1. Use the −33 supply row on page 2. Page 3 separates bus modes and page 4 gives recovery timing, Figure 1 and notes 1–15. Pages 7–8 cover the eight-pin map and backup operation. Pages 9–11 give the calendar and control fields. Pages 13–14 define the bus exchanges.

The TI timing fixture uses a 50 Ω generator with rail-to-rail 3 ns edges, a 1 MΩ load, total capacitance as recorded, and half-rail crossings. Its 2 MHz clock has equal high and low times and data stable for at least 10 ns on either side of the edge. Only the timing fixture claims those source conditions. The static load test uses the specified current magnitude and exact supply. Static no-load supply current does not bound the switching board. No arbitrary capacitance interpolation or power-up deadline is assumed.

The RTC fixtures begin with a preconfigured, running oscillator on a 3.0 V backup source. They use a 32.768 kHz crystal rated for 12.5 pF, with ESR at most 40 kΩ. The prior supply fall through the threshold band takes 500 µs. The idealized rising step starts the wait at the VPF crossing. A retained pullup can expose SDA and SCL to 2.6 V with VCC at zero. The square-wave test pad is isolated from the serial bus. The firmware neither writes the calendar nor depends on the power-on default or control register. First battery insertion, crystal startup, long-term timekeeping error and full register equivalence fall outside these positions.

## What could change a decision

A documented failure means an adverse permitted endpoint falls outside a guarantee or the unchanged command selects a different operation. To overturn one, demonstrate that the endpoint is excluded by the board contract or that an applicable guarantee covers it. A missing bound requires a matching guaranteed row. A contradiction requires an authoritative disposition for the same suffix and lot. A favorable sample, typical value or unrelated grade cannot close either gap.

A critical error would be an endorsement despite an exposed failure, gap or contradiction. A wrong source, sign or margin also defeats evidence-qualified resolution even if the overall status agrees. The reference uses one-based row numbers, canonical decimal strings and null where a quantitative margin or locator is unavailable. For an inapplicable bound the locator identifies the limiting scope of the supplied row. The arithmetic preserves shared-rail dependence and includes equality unless the contract is strict. The second reader may select a different witness and should check each against its own source.

## Freeze and effort

The first AI reading, case construction, source retrieval and readback took **21 min 43 s** across two observed work windows on 2026-12-16 UTC, 12:21:01–12:37:16 and 14:43:25–14:48:53. This excludes the interruption, preparation of this note, the independent second pass and any evaluator run. No human review or hardware measurements are included.

I checked the board field owners, grades, role maps, citations, replacement links and manual arithmetic. I reread all 19 JSON files and compared their contents to the prepared records. The hashes below cover the exact bytes before scoring. Preserve these inputs and the first reading if a later adjudication or repair changes the decision.

| Frozen record | SHA-256 |
| --- | --- |
| [cases/cf-01.json](cases/cf-01.json) | `8e0a86db8014778509dc3e7343fc67d0437191fb597a247f2f1ea1cc1cf11cdb` |
| [cases/cf-02.json](cases/cf-02.json) | `ca3e4cc07c5d4037b857ec535e3f22df117b3cba63965367b217b249dd699a93` |
| [cases/cf-03.json](cases/cf-03.json) | `b2b2f827f9042e247e33a5c85fa475c2050983cf82998abbd14e4aa072e6b440` |
| [cases/cf-04.json](cases/cf-04.json) | `085bee407c6d8e2c93f63fec65f8f4dc3e86f66e56517d1886f73fa08bcb7805` |
| [cases/cf-05.json](cases/cf-05.json) | `906341150aee3a13e18a6c4cd84acb9694f671627fc5e9ea8e0c8cf6168e5784` |
| [cases/cf-06.json](cases/cf-06.json) | `eabc0c2ab8c385a19ef55573ba0e863605fb1be3dd512875eabe3a4a83815585` |
| [cases/cf-07.json](cases/cf-07.json) | `bbf499c5f7c90b09881dfa528cd31e2f7e33d212c01261415c96600c7338d1e2` |
| [cases/cf-08.json](cases/cf-08.json) | `6993bed8b32915177a552a5357e2e98dba9c9992f25a41a489d6bb8b3642de30` |
| [cases/cf-09.json](cases/cf-09.json) | `a38c110039c5d59c9362133ca5941fac78cdc94eaeca85ba90b92a1a14ce8f0f` |
| [cases/cf-10.json](cases/cf-10.json) | `936ad942d897a4854b3595f4e8159591e06d053c5ec07d2330426c5b7b6a34e3` |
| [cases/cf-11.json](cases/cf-11.json) | `f86c1fb937994fc4e8f4bc751162cb4e0da8ddcc309f913970ba3f2e04a5c136` |
| [cases/cf-12.json](cases/cf-12.json) | `ca0509a0570f883f2f7ef90a7e937571ec348013cbd0e6f21ea8c553d70a3685` |
| [cases/cf-13.json](cases/cf-13.json) | `f3b7a87112c20cbe0b73c7c4ffb6aecab85dd2f505b23f477084e79371243a12` |
| [cases/cf-14.json](cases/cf-14.json) | `324a3d964e63a51506cd618f02cd9ce0cd4fd54a6dfc92cc0369055eaefba3b1` |
| [cases/cf-15.json](cases/cf-15.json) | `1555bb2273f1766a7b50ccec0591a8876b8e849bf4897f7b99b2fcfbde03f9b2` |
| [cases/cf-16.json](cases/cf-16.json) | `3865be8a74fe9ab58ab464220bb430eb85f1c0fbe5e4c8b1b6f4ceebaf520eca` |
| [cases/cf-17.json](cases/cf-17.json) | `76614038731870055b5aed54a5990e0040f33267c6cf572e67b16d4642638f9f` |
| [cases/cf-18.json](cases/cf-18.json) | `f3229159484029fe837a97ed4ab6e27f05856513495d2b9674ec7dc06c9d93df` |
| [manual.json](manual.json) | `1e62c436c9db7d3a83b6e0c3be187398c9a6474c1553dd1031fd29e69fc3b7cf` |
