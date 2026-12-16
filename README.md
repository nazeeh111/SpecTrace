# SpecTrace

**Can the board keep its hardware and firmware?** Check one exact replacement at one position. Start with the limiting requirement, inspect the source cell and replay the result when a correction arrives.

| Trigger buffer at U4 | Guaranteed delay | Board budget | Worst margin | Document support |
|---|---:|---:|---:|---|
| Initial review | 9.5 ns | 10 ns | +0.5 ns | Supported |
| Bulletin awaiting review | — | 10 ns | — | Unknown |
| E1 applied | 11.5 ns | 10 ns | −1.5 ns | Failed |

The smallest increase in the allowed delay is **1.5 ns**. That would change the requirement and needs a new review. [U9](src/spectrace/examples/control.json) retains its original result. This example uses a fictional device and bulletin to exercise the complete decision path.

## Run locally

Python 3.11 or later. The installed app, CLI, report viewer and replay engine have no runtime dependencies outside Python.

```sh
git clone https://github.com/nazeeh111/SpecTrace.git
cd SpecTrace
python3 -m venv .venv
. .venv/bin/activate
python -m pip install .
spectrace demo --out local/drill
spectrace replay local/drill/after.replay.json
spectrace app
```

The app opens a loopback session. Select a position, switch between the installed part and replacement, then click a requirement for the cited revision, header, conditions and notes. Edit a copy of a case or import local JSON. Save the case or export the model-free replay before closing. `spectrace report -o local/review.html` writes a standalone read-only viewer. Exports contain the declared board and evidence, so keep them private when needed.

## Check your own position

Start with a [complete example](src/spectrace/examples/sync.json) and the [input guide](docs/input.md). KiCad PCB, XML netlists and connection CSVs can be joined to declared operating modes, firmware contracts and reviewed source facts. Install `'.[pdf]'` for local PDF extraction. Imported pages and proposed facts have no authority to endorse a part.

```sh
spectrace example sync -o local/before.json
spectrace example corrected -o local/after.json
spectrace check local/before.json --journal local/history.db
spectrace check local/after.json --journal local/history.db --all
spectrace history local/history.db sync --backup local/backup.json
spectrace recover local/backup.json local/restored.db
```

## Scope of the decision

Each exact part is compared with the board independently. The candidate needs every applicable check supported. Failed means the document contract cannot guarantee a requirement. Unknown or conflicting evidence withholds endorsement. Measured hardware behavior, safety, regulatory acceptance and qualification remain separate. The engine cannot detect facts omitted from every supplied source. The reviewer owns the completeness of the position, operating envelope and document inventory.

The current profiles cover bounded logic, a single addressable pixel, SPI acquisition, passive I²C peripherals and two-segment repeaters. The [engine](src/spectrace/engine.py) computes signed bounds, uses shared variables and avoids combining incompatible modes. The [tests](tests) exercise corrections, evidence omissions, conflicts, byte changes, crash rollback and replay. Run them with `python -m pip install '.[dev]'` and `python -m pytest`.
