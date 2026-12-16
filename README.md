# SpecTrace

**Can this exact part take the same place on the board without changing hardware or firmware?** SpecTrace checks the installed part and the replacement independently. Open the limiting requirement, read its signed margin and follow the cited cell to the source.

[Download the app](https://github.com/nazeeh111/SpecTrace/releases/tag/v0.2.0) · [Bring a board](docs/input.md) · [Inspect the sources](docs/sources.md) · [Check the evaluation](benchmarks/README.md)

## One bulletin changes the decision

| Trigger buffer U4 | Worst propagation delay | Board budget | Margin | Document support |
|---|---:|---:|---:|---|
| Initial review | 9.5 ns | 10 ns | +0.5 ns | Supported |
| New bulletin pending | — | 10 ns | — | Unknown |
| E1 validated | 11.5 ns | 10 ns | −1.5 ns | Failed |

The budget would have to grow by **1.5 ns**. That is a change to the contract, so the unchanged swap fails. [U9](src/spectrace/examples/control.json) keeps its original decision. These fictional devices exercise a complete positive-to-negative change. A separate [Microchip erratum](docs/sources.md#a-manufacturer-correction-with-a-numeric-reversal) takes a real SPI high-time check from +150 ns to −112.5 ns. Other requirements remain open.

**Document support only.** An endorsement needs a reviewed source inventory and every required candidate check supported in every mode. A failed guarantee does not predict the behavior of an individual chip. Unknown or conflicting evidence blocks endorsement. SpecTrace has not qualified hardware.

## Run it

Use Python 3.11 or newer. The [single-file app](https://github.com/nazeeh111/SpecTrace/releases/download/v0.2.0/SpecTrace-0.2.0.pyz) and core wheel run without a model, service or third-party runtime packages.

```sh
python3 SpecTrace-0.2.0.pyz demo --out local/drill
python3 SpecTrace-0.2.0.pyz replay local/drill/after.replay.json
python3 SpecTrace-0.2.0.pyz app
```

For an installed command and the source, run the following.

```sh
git clone https://github.com/nazeeh111/SpecTrace.git
cd SpecTrace
python3 -m venv .venv
. .venv/bin/activate
python -m pip install .
spectrace app
```

Select a position, switch between the two parts and click a requirement to see the conditions, notes and exact source revision. Search for a signal such as `vih`, compare reviews, or edit the operating envelope and firmware. Import a case or verified replay as JSON. **Add evidence** loads a board, conditions, firmware, a PIO program or a dated source into a copy. A staged source blocks support until reviewed. **Review scope** records who checked the changed sources and why. Export the result before closing the in-memory session. The app binds to loopback. In a restricted environment it can save a read-only viewer. Use `spectrace report -o local/review.html` to make a portable report directly.

## Try the evidence

| Example | Result on the supplied position |
|---|---|
| [Pico driving a WS2812B-V5/W](src/spectrace/examples/pixel.json) | −0.53 V at DIN high and −80 ns on T1L. An [already translated installation](src/spectrace/examples/pixel-shifted.json) clears those two checks but still lacks complete evidence. |
| [PCA9517DR with stretching](src/spectrace/examples/pca-e.json) | The marked D copy and E prohibit stretching across the repeater. A different 20-page D copy is silent. No copy supports this requirement. |
| [Continuous SPI input](src/spectrace/examples/clock-erratum.json) | The corrected minimum is 1,292.5 ns. The unchanged shortest pulse is 1,180 ns. |

Both representations of D carry the same March 2012 revision label. [The source audit](docs/sources.md) distinguishes the two artifacts, records the corrected interpretation and separates the B-side accelerator warning from the protocol prohibition.

```sh
spectrace example pixel -o local/pixel.json
spectrace check local/pixel.json --all
spectrace example sync -o local/before.json
spectrace example corrected -o local/after.json
spectrace check local/before.json --journal local/history.db --export local/original.json
spectrace check local/after.json --journal local/history.db
spectrace replay local/original.json --against local/after.json
spectrace history local/history.db sync --backup local/backup.json
spectrace recover local/backup.json local/restored.db
```

## Bring your own evidence

The [input guide](docs/input.md) covers KiCad PCB, XML netlist and connection CSV imports, exact ordering variants, separate firmware constraints and joint operating modes. Profiles cover logic, a single addressable pixel, SPI acquisition, SPI targets, passive I²C peripherals and repeaters. The [engine](src/spectrace/engine.py) uses exact affine bounds for shared quantities and a conservative passive bus calculation. It checks loaded logic, topology, startup, unpowered states and timing alongside mechanical and protocol requirements.

Install optional tools with `python -m pip install '.[pdf,review,eval]'`. [LangChain extraction and resumable LangGraph review](docs/review.md) keep proposals separate from approved facts. Remote extraction requires explicit consent for the exact request and destination. The Langfuse evaluation runs locally. Reports, replays and databases contain the supplied design. Keep private inputs and outputs out of version control.

## Results and limits

The frozen engine made **zero false endorsements** on 42 positions across seven previously unseen families. It resolved **29 of 30** decidable cases with both the evidence and signed margin checked. The public-device subset scored 9/10 on decidable cases. All seven positive cases were synthetic. No independent human benchmark was performed. The repaired rerun reached 30/30 on the disclosed cases.

Read the [two independent AI review passes, errors, costs, model comparison and 168 incremental checks](benchmarks/README.md). Neither small-model baseline resolved a decidable case with proof. No model can issue a verdict.

## Reproduce

```sh
python -m pip install '.[dev,pdf,review,eval]'
python -m pytest
python tools/clean_check.py spectrace
python benchmarks/score.py --check
python benchmarks/compare.py --check
python benchmarks/omissions.py --check
```

The [clean verification job](.github/workflows/verify.yml) adds an isolated browser, live loopback, the real PCB and PIO imports, the optional SDKs and public PDF checks. The offline suite needs no vendor files. See [provenance](NOTICE.md) for third-party material.
