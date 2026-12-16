# Building a position

An input is a local JSON object with `format` equal to `spectrace/1`, stable case `id`, `title`, exact ordering identities `incumbent` and `candidate`, a `board`, a closed inventory of `documents` and per-part `reviews`. Keep manufacturing suffix, package, manufacturer, silicon stepping and relevant lot in the part identity. A board BOM string alone is insufficient. See [the complete fictional position](../src/spectrace/examples/sync.json).

## Connect the board

`spectrace netlist board.kicad_pcb U4 -o position.json` reads a KiCad board. An XML netlist export or a UTF-8 CSV with the following header also works.

```csv
ref,pin,net,role,footprint,value
U4,1,MUTE,OE_N,SOT-23-5/0.95,G10
MCU,5,MUTE,GPIO,LQFP,MCU
```

Use all pad rows and their peers. The import keeps the reference, footprint identifier, BOM value, pad numbers, pin functions, net names, remote peers and SHA-256 of the source bytes. Supply a checked `--roles` JSON map when the file lacks pin functions. Confirm ground aliases, strapping, output sharing and unconnected pins manually. An NC pin requires `{"net":"NC","role":"NC","peers":[]}`. A missing pad, unidentified peer, duplicate contact or unknown land pattern blocks acceptance. Split pads require a reviewed conversion. Artwork, planes, parasitics and package drawing interpretation remain the reviewer's responsibility.

`spectrace assemble identity.json board.kicad_pcb conditions.json firmware.json incumbent.json candidate.json -o case.json` joins a position to its requirements and reviewed document objects. The identity file declares `id`, `ref`, `profile`, `incumbent`, `candidate` and optionally `roles`, `bindings` and `title`. The conditions file contains `fixed` and nonempty `modes`. Firmware is a separate JSON object. Each mode has a unique `name`. A field can have one owner only. Put firmware requirements in `firmware` even if they have one value across modes. Acquisition and conversion deadlines may also be electrical constraints supplied in fixed conditions or individual modes. Put changing rails, temperature and loads together in each mode. Enumerate every allowed joint mode, including adverse startup and off-state envelopes. Bounds within a mode denote simultaneous possibilities.

Every position compares the declared footprint, worst-case height, full pad functions, recommended supply and ambient ranges, current budget, high and low input thresholds, input peak, high and low leakage versus residual driver capacity, drive topology, protocol, rate, reset state, first access wait, powered-off behavior, exposed input voltage and leakage. `driver_high` and `driver_low` are the minimum high and maximum low delivered at the pin under the specified load. `source_reserve` and `sink_reserve` are guaranteed remaining current at those levels after other consumers. Use **positive magnitudes** for all currents. Keep sample-only observations out of guaranteed bounds. To bind those inputs to source rows, set `board.bindings` to e.g. `{"driver_high":"min","driver_low":"max"}` and add matching `board.driver_high` and `board.driver_low` facts in a document with `applies` equal to `["@board"]`.

| Profile | Additional checks |
| --- | --- |
| logic | Output high/low under load, test currents, capacitive load, propagation, function, enable and polarity |
| pixel | Single receiver, word length, color and bit order, high and low times of both symbols, strict reset when specified |
| spi-target | Serial target, SCK high and low width, transfer mode, configuration words, unchanged image identifier and I/O mapping |
| spi-adc | Output load and timing, setup, hold, edge, commands, register behavior, word, code, reference, input range, source resistance, sample rate, acquisition, conversion, resolution, mode and CS |
| i2c | Address, word and bit order, commands, registers, setup, hold, stretching, arbitration, output low and passive bus |
| repeater | Two passive segments, both supplies, contention after first low, B-side acceleration, cascade, enable sequencing, propagation in both directions and bus protocol |

See [the duty list](../src/spectrace/profiles.py) for the field names. `lower` requires board ≥ part and `upper` requires board ≤ part. Grade is the source column. For example, `delay_budget` must be at least the **maximum** delay. `same` compares categorical values with exact types. Use unambiguous register/protocol contract identifiers only after checking commands, defaults, address bits and side effects in full. `requires` compares an explicit Boolean requirement to a capability. A false requirement means the feature is excluded by design. A missing field cannot exclude the check.

For each passive side supply `pullup`, `capacitance` (including every stub and pin), `bus_leak` (total worst-case sinking leakage), `receiver_high`, and a `rise_window` of `30-70`. The second side uses a `b_` prefix and `vccb`. The corresponding part limits are `rise_max`, `iol_test`, `cl_max`. Include all devices on that bus when setting the strictest limit. An active pullup, buffer chain, distributed line or transfer function outside these assumptions needs additional review.

## Quantities and conditions

Quantities are decimal strings such as `"3300 mV"`, `"1.7..1.9 V"` or `{"nominal":"2.2 kohm","tolerance":"5%"}`. The [unit map](../src/spectrace/units.py) is case sensitive. Also supported are absolute tolerances, e.g. `"3 mV"`. Use `{"of":"vdd","scale":"0.7","offset":"-25 mV"}` for a shared dependency. A reference points to a board variable, never another device's value. Independent ranges do not cancel. Each shared affine term cancels algebraically before extremizing. There is no interpolation across rows. A guard such as `"when":{"vdd":{"range":"1.65..1.95 V","unit":"V"},"name":"Read"}` must cover the entire joint mode. A partial intersection is unresolved. Split the physical modes or supply a guaranteed envelope. Keep condition boundaries inclusive unless the check itself declares `"relation":"strict"`.

## Evidence and scope

A document has a unique `id` without #, `kind` (datasheet, board, firmware, erratum or notice), `source` (HTTPS URL, local content address or fixture identifier), `revision`, `date` (YYYY, YYYY-MM or YYYY-MM-DD), `applies` (exact identities), `status` and `rows`. Use `["*"]` for a possible global prohibition, never for a guarantee. Keep the raw SHA-256 on local imports. A pending document immediately withholds endorsement. Do not transcribe a later PDF into an older revision.

A row has a `key`, `grade`, `value` and a `cite` object containing a positive printed `page`, `table` or section, `row`, `column`, `header` including conditions, and `notes` including all relevant footnotes. Use an explicit empty array when no footnote applies. Encode material restrictions as `when` guards or `ban` rows as well. The engine cannot infer the meaning of prose. A `target` can narrow a multi-part document. Check each variant explicitly. Expected grades are min, max or statement. Typical, simulated, example and absolute data have their own ineligible grades. For an erratum, reference an earlier fact with `"replaces":"document-id#1"` (one-based). A new applicable `ban` is a statement whose value explains the prohibition. Never overwrite the old document to issue a correction. An applicable erratum or notice with only an ineligible value for a required limit leaves that check unresolved. A prior datasheet cannot fill in the lost value. A guaranteed row and an accompanying typical value in the same bulletin can coexist.

```sh
spectrace document new.pdf --kind erratum --id E2 --revision 2 --date 2026-02-12 --applies DEMO-G12-Q5 -o pending.json
spectrace add case.json pending.json -o outstanding.json
spectrace scope outstanding.json
```

After a reviewer has reconciled every applicable document, added all required conditions and verified the evidence at each source, inspect the scope of the **edited** case. Use `spectrace attest edited.json candidate DIGEST --reviewer NAME --reason REASON -o reviewed.json`. Repeat for the incumbent if necessary. A receipt records responsibility and detects change. It cannot authenticate a reviewer or prove the declared source inventory was complete. Keep revisioned cases locally and rerun after every correction. No background service checks publishers for updates.
