# How often did SpecTrace get the decision right?

## Release evaluation

**12 of 12 decidable records met both independent evidence checks. No false endorsements occurred in 16 records.** The [release code](https://github.com/nazeeh111/SpecTrace/commit/2d35da3c064d36330d0df2d50caa10a436dd5f5c) and [seven evaluator hashes](release.sha256) were frozen before the [new reference readings](https://github.com/nazeeh111/SpecTrace/commit/7999680e51c9149c24def83e2032d3e1f88bcb37). This is the test of the evaluator after the incomplete-bulletin repair. The previous two runs below involved earlier versions. They have separate denominators.

[Reference decisions](final/manual.json), [duty-by-duty notes](final/notes.md), [blind witnesses](final/blind.json), [independent derivations](final/blind.md) and [actual outputs](final/results.json) cover 15 positions. Two of the 16 records are snapshots of the same position. All labels agree across the two readings and the engine. The five approvals are closed fictional contracts. Four cases use actual TI selector, comparator and adder publications under hypothetical board conditions. These test three decisive failures and one abstention. The three unknowns and one conflict remain in the false endorsement denominator.

| Population | Supported | Failed | Unknown | Conflicting | Evidence-qualified | False endorsements |
|---|---:|---:|---:|---:|---:|---:|
| Commercial extracts | 0 | 3 | 1 | 0 | 3/3 | 0/4 |
| Fictional decoder and SPI product unit | 5 | 4 | 2 | 1 | 9/9 | 0/7 |
| Total | 5 | 7 | 3 | 1 | 12/12 | 0/11 |

Both independent readings are by Codex, without a human engineer or bench. The first took about 26 minutes including the ledger. The second took about 21 minutes including documentation. The TI text, limits and suffixes were checked. The second reader could not visually verify the package drawings. The four commercial cases cannot support a positive conclusion. The sample does not estimate deployment error rates or human performance.

### Independent correction and omissions

The two reviewers gave the same output-high witnesses in [station01](final/cases/station01.json) and [station09](final/cases/station09.json). On the unchanged panel the decoder's high-level margin moved from **+5 mV** at D33#22 to **−10 mV** at D33E#1. The [incremental update](final/revisions.json) recomputed the replacement, retained the installed device and matched the full decision byte for byte. Reusing the old receipt could not endorse the correction.

The same [revision check](revisions.py) then challenged the five new supported controls, removing 181 guarantees, 170 board or firmware fields, 167 connection or package items, 20 source metadata fields and 30 citation fields. All **568** omissions blocked support, with 530 unknown and 38 failed. These probes were generated after reference disclosure. Across this and the two [earlier batches](#omission-stress-test), all **1,933** release probes blocked support. That total comprises 1,809 unknowns and 124 failures. There are 17 distinct fictional positive controls. The probes are dependent and add no new families.

## Earlier evaluations

**First exposure to seven new families gave 29/30 evidence-qualified resolutions and zero false endorsements.** The 42 positions include 35 where an endorsement would be wrong and seven fully supported cases. Every supported reference comes from a closed fictional specification. These data cannot establish positive accuracy for commercial parts, an industry-wide error rate, or hardware qualification.

## First run and repairs

The [protocol](protocol.md) and [engine fingerprints](frozen.sha256) preceded challenge construction. The [first public engine](https://github.com/nazeeh111/SpecTrace/commit/7cf3bd9fbbea79fec17ab91e12c16c3c859146ea) contains that frozen code. Two fresh Codex reviewers independently constructed the public and fictional suites from the neutral contract. Two further fresh readers received the cases without labels or evaluator code. They reconstructed decisions and checked source locators and arithmetic. These are independent AI readings from the same model family. No human engineer, bench or independent lab participated. “Unseen” refers to evaluator development. No claim is made about model pretraining.

The readers agreed on all 42 statuses. For three unknowns the second reader cited the inapplicable cell while the first recorded no usable reference. Equivalent decimal spellings compare exactly. The input SHA-256 digests, manual derivations and replicable witness comparisons are available in the [public review](public/notes.md), [independent public check](public/blind.md), [closed review](closed/notes.md) and [independent closed check](closed/blind.md). Inputs are exact manufacturer extracts with hypothetical connections or closed fictional data. A copy gets a scope receipt before evaluation. No expected labels or expected margins enter the engine.

| Family | Cases | Decidable | First correct with evidence | After repair |
|---|---:|---:|---:|---:|
| Nexperia 74HC86 and 74HCT86 | 5 | 4 | 4 | 4 |
| TI 9555 expanders | 2 | 1 | 1 | 1 |
| Microchip 24xx256 | 4 | 3 | 3 | 3 |
| Analog Devices AD7476A and AD7477A | 3 | 2 | 1 | 2 |
| Fictional majority voter | 8 | 7 | 7 | 7 |
| Fictional I²C sensor | 10 | 7 | 7 | 7 |
| Fictional SPI converter | 10 | 6 | 6 | 6 |
| **Total** | **42** | **30** | **29** | **30** |

The initial 96.7% exceeds the requested 80% threshold on this finite set. The public-only result was 9/10. There were no false endorsements in either suite, including all 12 unknown or conflicting cases. The public cases test ten rejections and four abstentions. They do not test commercial acceptance. Family members share source tables. The observations are correlated.

[Initial output](first/results.json) covers all 42 decisions. Three label errors were overly cautious. On [bench-07](public/cases/bench-07.json) the 750 ns deadline was an electrical condition. Restricting it to the firmware file obscured an 800 ns maximum and a −50 ns shortfall. Two contradictory notices in [od-w7](closed/cases/od-w7.json) and [rs-g3](closed/cases/rs-g3.json) produced unknown instead of conflicting. [The repair](https://github.com/nazeeh111/SpecTrace/commit/a3508347b3ac066133a55caec9b880b801dda715) recognizes independent deadlines and admits competing notices without letting a notice establish a guarantee alone. [The disclosed rerun](results/results.json) has 42/42 labels, 30/30 decidable witnesses and zero false endorsements. This rerun has seen the cases.

## Fresh confirmation after the first repair

We [froze the revised evaluator](https://github.com/nazeeh111/SpecTrace/commit/1c7a6b1199772478fbe533a87cdbe3349b8ad390), then commissioned [a new reference set](confirmation/notes.md) and [an independent blind reading](confirmation/blind.md). Both are AI evaluations. The first reading took 21 min 43 s of active work and the second about ten minutes. The second reader checked PDF text and table extracts. The references [preceded the run](https://github.com/nazeeh111/SpecTrace/commit/518ce7350d34ae1137e4cb44e6a2c3379e9d7b71). [All 18 labels agreed](confirmation/results.json), with zero false endorsements on the 13 nonpositive cases and 14/14 resolutions with both witnesses.

| Family | Cases | Decidable | Resolved | False endorsements |
|---|---:|---:|---:|---:|
| TI 1G79 flip-flops | 4 | 3 | 3 | 0 |
| Maxim DS1307 and DS1338 clocks | 5 | 4 | 4 | 0 |
| Fictional TallyPort counter | 5 | 4 | 4 | 0 |
| Fictional CheckBay CRC unit | 4 | 3 | 3 | 0 |

The nine public-device inputs provide seven decisive failures and two abstentions. All five supported examples are fictional. The current release still reproduces the complete [recorded results](confirmation/results.json), including cited evidence and margins. The model comparison below uses only the original 42 cases.

## Omission stress test

These are post-disclosure mutations. They test omission handling with a **fresh** coverage receipt per trial, preventing a stale hash from deciding the outcome. Each trial removes one required item. For a missing guarantee the original row is replaced at the same address with an ineligible example. The seven original supported fictional cases and the five new ones are the controls.

| Probe | Trials | False endorsements before bulletin repair | After |
|---|---:|---:|---:|
| [Original seven](omissions.py), 250 lost guarantees and 230 board or firmware fields | 480 | 0 | 0 |
| [New five and coverage checks across all twelve](stress.py) | 885 | 1 | 0 |
| **Total** | **1,365** | **1** | **0** |

The expanded probes contain 186 lost guarantees, 177 input gaps, 380 package and connection omissions, 22 missing passive-bus inputs, 48 source metadata omissions and 72 missing citation fields. [The initial run](results/stress.json) caught a false endorsement in [cf-09](confirmation/cases/cf-09.json). Losing the 26.1 ns replacement **and its replacement link** let the old 25 ns limit become authoritative again. [The repair](https://github.com/nazeeh111/SpecTrace/commit/2d35da3c064d36330d0df2d50caa10a436dd5f5c) requires an eligible guarantee in each applicable bulletin that addresses a requested limit. The old value cannot settle an incomplete correction. A real guarantee and typical column may coexist.

The [expanded rerun](results/stress-repaired.json) changed only that result to unknown. In the [original run](results/omissions.json) a different lost converter correction in rs-r9 had been counted as failed. The [original-suite rerun](results/omissions-repaired.json) now marks it unknown. Neither result endorses the converter. These first two repaired batches total 1,279 unknown and 86 failed. The [pre-repair checkout](https://github.com/nazeeh111/SpecTrace/commit/8e450a88ff60e1c32f68301335c49cd19ed66642) retains the failing check. These mutations add no independent families and cannot detect a notice completely absent from all input and history.

## Model review on the same evidence

Both arms see the unchanged board and the same normalized public or fictional candidate cells, header dictionary, footnotes, physical conditions and duties. Direct review uses source order. Table-aware retrieval joins every matching row to each requirement, preserves duplicates and competing limits and marks empty joins. This tests placement and missing-row cues on matched information. It does not measure end-to-end PDF recognition, a vector database or autonomous engineering.

[The runner](../tools/choice.cpp) uses Qwen3 0.6B Q4_K_M, weight SHA-256 `7f4030143c1c477224c5434f8272c662a8b042079a0a584f0a27a1684fe2e1fa`, CPU-only [llama.cpp 1579b02](https://github.com/ggml-org/llama.cpp/commit/1579b02545274244eb159d204218d8dfab37baf0), four threads and an 8,192-token window. Each independent prompt selects the largest initial logit among A–D and greedily generates the remainder of one line up to 48 tokens. The requested fields are label, source row, signed margin and unit. A valid label alone cannot resolve a decidable case. The parser counts malformed labels as errors. [Raw initial decisions](comparisons/initial.jsonl), [rotated choices](comparisons/balanced.jsonl), [costs and parsing controls](comparisons/metrics.json) and [prompt construction](models.py) are public.

| Run, 42 positions each | Label errors | Invalid labels | False endorsements | Correct with proof / 30 | Input + generated tokens | Inference seconds |
|---|---:|---:|---:|---:|---:|---:|
| Direct, worked answer | 19 | 0 | 0 | 0 | 109,166 + 462 | 731.833 |
| Retrieval, worked answer | 19 | 0 | 0 | 0 | 110,130 + 462 | 740.280 |
| Direct, rotating choices | 40 | 22 | 5 | 0 | 108,788 + 963 | 804.321 |
| Retrieval, rotating choices | 40 | 31 | 2 | 0 | 109,752 + 1,033 | 814.069 |

In the [first comparison](https://github.com/nazeeh111/SpecTrace/actions/runs/49773529385) every reply copied the example failure. All seven supported cases were rejected. In a [sensitivity run](https://github.com/nazeeh111/SpecTrace/actions/runs/49780669513), we removed the worked answer and rotated option meanings by position. The direct model began with A 41 times and retrieval 42 times. Counting the first forced token even when the remaining format is invalid gives **10 and 9 false endorsements** respectively. Neither result justifies a model endorsement or a retrieval advantage. The model comparison is specific to one small model and decoder, with substantial format and positional bias.

[Langfuse scores](comparisons/balanced/langfuse.json) cover 126 case-method pairs per run using local experiments with network reporting disabled. The SDK checks labels, false endorsements and evidence-qualified decisions against the separate scorers. The [original scores](comparisons/initial/langfuse.json) and [individual matched outputs](comparisons/balanced/results.json) are available without a provider.

## Revision cost and effort

The [transition records](results/timings.json) include four changes on each of the 42 cases. A bulletin outside the scope preserves both evaluations. A pending candidate bulletin, a validated restriction and its correction each preserve the installed part. **168/168** incremental results match full canonical recomputation. **210/336** part evaluations were reused. For each transition we checked equality of the entire decision, including evidence, margin and status, and checked invalidation for previously uncited restrictions.

One macOS CPython 3.12 run used **2.262 CPU seconds** for incremental checks and **5.434 CPU seconds** for full checks. Elapsed sums were 160.31 and 443.25 seconds on a shared host. The cost comparison measures the in-memory evaluator only and excludes I/O, journal integrity verification, model inference and human review. The order is fixed and the run is unreplicated. Machine timings will vary. The journal additionally verifies the previous decision before reuse.

Manual effort was measured in reviewer session time. The closed and public author passes took 14m16s and 21m55s. Independent checks took about 14m and 10m. These sessions partially overlapped. This measures AI-assisted reading and manual arithmetic, not human labor savings. The 168 recorded model calls used 437,836 input and 2,920 generated tokens in 3,090.503 seconds summed across prompts. There were no paid inference API calls. The two preliminary local model probes and interrupted setup are excluded. The public [standard hosted runner](https://docs.github.com/en/billing/concepts/product-billing/github-actions) has no per-minute compute charge for public repositories. Local electricity, service subscriptions, development-agent billing and engineering labor were not metered. No total dollar cost is inferred.

## Recompute

From a checkout with SpecTrace installed, run the following without network or model access.

```sh
python benchmarks/score.py --check
python benchmarks/confirm.py --check
python benchmarks/confirm.py --final --check
python benchmarks/revisions.py --check
python benchmarks/omissions.py --check
python benchmarks/stress.py --check
python benchmarks/compare.py --check
python benchmarks/score.py --timed --output local/timing
```

To repeat the initial run, use a separate checkout of [the pre-repair evaluation commit](https://github.com/nazeeh111/SpecTrace/commit/3ce43874eac54a8b3c304d574503999fec6e4e20). The engine and test cases match the first exposure. Its score file must stay unchanged.

```sh
shasum -a 256 -c benchmarks/frozen.sha256
PYTHONPATH=src python3 benchmarks/score.py --check --output benchmarks/first
```

For fresh generation, follow [the manual CPU workflow](../.github/workflows/compare.yml). Use a new output path for each invocation. Omit `--balanced` for the original prompt. Generation can vary across builds and hosts. The checked-in records provide model-free regrading. A future prospective assessment requires new families frozen before access to their results.
