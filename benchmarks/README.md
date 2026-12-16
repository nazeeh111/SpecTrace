# How often did SpecTrace get the decision right?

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

## Omission stress test

A separate [stress test](omissions.py) starts from the seven positive fictional cases. Each trial removes one mandatory input or replaces one uniquely supporting fact with an ineligible example at the same address. The evaluator receives a **fresh** coverage receipt, so stale hashes cannot explain abstention. All [480 probes](results/omissions.json) block endorsement, including 250 lost guarantees and 230 missing board or firmware fields. These are mutations of existing cases. They add no independent families or evidence about restrictions absent from all documents.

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
python benchmarks/compare.py --check
python benchmarks/score.py --timed --output local/timing
```

To repeat the initial run, use a separate checkout of [the pre-repair evaluation commit](https://github.com/nazeeh111/SpecTrace/commit/3ce43874eac54a8b3c304d574503999fec6e4e20). The engine and test cases match the first exposure. Its score file must stay unchanged.

```sh
shasum -a 256 -c benchmarks/frozen.sha256
PYTHONPATH=src python3 benchmarks/score.py --check --output benchmarks/first
```

For fresh generation, follow [the manual CPU workflow](../.github/workflows/compare.yml). Use a new output path for each invocation. Omit `--balanced` for the original prompt. Generation can vary across builds and hosts. The checked-in records provide model-free regrading. A future prospective assessment requires new families frozen before access to their results.
