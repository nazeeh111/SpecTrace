# Extraction, privacy and review

The core uses only Python. For the optional workflow install `python -m pip install '.[pdf,review,eval]'`. Use a dedicated local directory with limited access. Staged pages, checkpoints, journal backups, reports and exported bundles can contain private designs. Never commit those files or upload them for comparison.

## Import from the application

In `spectrace app`, choose **New position** for a private case. Enter a unique name, board reference, profile and both ordering codes. All checks start open. **Edit inputs** lets you fill in conditions and firmware with units. Use the raw JSON view to add joint operating modes or typed categorical values. The command-line equivalent is

```sh
spectrace new acquisition --ref U4 --profile spi-adc --incumbent "Installed order code" --candidate "Proposed order code" -o local/acquisition.json
spectrace app local/acquisition.json
```

For an open position, select **Add evidence** and choose an input type. Only the current local process receives the file. The browser form accepts individual files up to 5 MB. Larger files or very large reviews can use the command line. No part of this form calls a model.

| Input | What changes in the copy |
|---|---|
| KiCad PCB, XML netlist or CSV | Enter the reference. Check footprint, value, connections and pad roles before signing. |
| Operating conditions | Replace both `fixed` and `modes` from a JSON file. |
| Firmware requirements | Replace the entire firmware object. Use all protocol and timing fields. |
| Pico pixel program | Load the supported WS2812 PIO loop and set the bit rate. The four pulse widths and rate change. Other requirements remain in force. |
| Datasheet, erratum or notice | Set document ID, kind, revision, publication date and scope. **Stage and download** extracts pages to a private JSON file and marks the source pending. Use that file for `propose` below. |
| Staged or validated evidence | Add an existing document or finish the review of an identical pending source. |

Changing connections, conditions or firmware reopens both reviews even if parsing yields the same values. Importing a board does not identify an exact ordering variant. Inspect the full case and edit the part identities if needed. **Export replay** keeps the selected snapshot. A local journal is the way to preserve a chain of snapshots. The portable HTML viewer only inspects saved results.

## Local path

```sh
mkdir -p local
spectrace document fixtures/notice.txt --id E2 --revision 2 --date 2026-01-04 --kind erratum --applies DEMO-G12-Q5 -o local/staged.json
spectrace propose local/staged.json local/review.db delay-recheck -o local/proposals.json
spectrace resume local/review.db delay-recheck -o local/recovered.json
spectrace review-form local/recovered.json -o local/decision.json
```

LangChain composes a table parser and a proposal normalizer. PDF pages retain text and detected grids. Pipe-delimited text supports reproducible review exercises. The built-in parser recognizes simple symbol, Min/Typ/Max, unit and condition columns. Read merged cells, notes, alternate pin functions, variant splits and restrictions in the original. Missing headers, drawing-only pages and OCR gaps require transcription. Review the complete page set, including material outside the retrieved table.

LangGraph stores a local SQLite checkpoint before an explicit review interrupt. An existing thread returns the previous checkpoint without extracting again. Change the source and use a fresh thread. The older checkpoint remains readable. The same decision can be retrieved again after a crash. Different answers cannot overwrite a finished thread.

The form copies the proposal digest and leaves every action undecided. Open `local/decision.json` and fill in the reviewer and rationale. Choose `accept`, `correct` or `reject` for each numbered row in order and give each decision a reason. Editing the claim on an accepted row is an error. Use `correct` with the full corrected claim to attach header, note, guard and supersession details. The additional array accepts omitted restrictions and other manually checked facts. Resolve every item in `flags` against its page and line in `review_flags`. If the restriction applies, transcribe it and set `action` to `included`. Use `row` for the one-based position in the final list of accepted and corrected rows followed by additions. Use `excluded` with a null row for an inapplicable warning. Explain each decision. Inspect any scan manually. A missing, undecided or stale disposition blocks validation. The flagger can miss wording and drawings. Review complete coverage before setting the confirmation flag. [The round-trip test](../tests/test_review.py) gives an executable example including a stale response.

```sh
spectrace resume local/review.db delay-recheck --decision local/decision.json -o local/validated.json
spectrace example sync -o local/position.json
spectrace add local/position.json local/staged.json -o local/pending.json
spectrace add local/pending.json local/validated.json -o local/updated.json
spectrace check local/updated.json --all
```

In the running app, use **Add evidence** with the staged JSON. A copy of the position appears in the list and pending evidence blocks endorsement. Use the same action with the validated document to complete that pending entry. Its ID, kind, source, SHA-256, revision, date and target list must match. This preserves the earlier snapshot. **Review scope** opens the affected part's inventory. Inspect the full documents, board and firmware before confirming. Record the name and rationale for each affected part, then **Export replay** to keep the new review. A review records coverage and leaves failed checks in force. Use a journal for a durable chain of prior decisions.

The accepted document still needs the position-level [scope review](input.md). For a changed PDF at an existing document ID, use `spectrace refresh CASE ID NEW_PDF --revision REV --date DATE -o local/changed.json`. Any change in the file digest, revision or date replaces the old rows with a pending source. This includes a new footnote outside every old citation. Save the original journal or replay before editing. The program has no automatic publisher feed.

## Optional model extraction

Only the explicit remote path sends any document content to a provider. Run `spectrace preview STAGED ENDPOINT MODEL -o local/request.json` to inspect the exact HTTPS chat-completions URL, body and digest. It makes no request. The body contains all extracted pages and tables, including whatever those pages reveal. Treat all inputs as private even if the JSON says public.

After approval for those exact bytes and destination, the operator may pass `--endpoint ENDPOINT --model MODEL --consent DIGEST` to `propose`. An optional `SPECTRACE_MODEL_KEY` is used only for this explicit path. The digest covers the staged input, full URL, model and request body. Any difference blocks sending. There are no redirects or automatic retries. The consent digest is an acknowledgement, not an authentication credential. No external provider has been qualified. Tests exercise this branch against a local mock only. Reviewers must separately authorize any third-party processing under their own policies.

LangSmith tracing is disabled around extraction and review. `spectrace evaluate benchmarks/results/results.json -o local/ratings.json` uses a Langfuse local experiment with tracing disabled, an offline transport and records of verdicts only. No cloud project, secret or subscription is required. It checks exact status agreement, false endorsements and evidence-qualified resolution. [The scoring plan](../benchmarks/protocol.md) explains the denominators.

## What can be replayed

The exported JSON contains normalized sources, file fingerprints where provided, requirements, receipts, status details, signed margins and the engine version. `spectrace replay FILE` checks the SHA-256 and reconstructs the decision without a model or framework. Match the engine version to the commit that generated the file. A digest can detect accidental changes. It provides no protection against an adversary who can replace both the input and digest. Keep independent copies of journal heads. SQLite transactions protect interrupted writes, and the hash chain covers each recorded prior event. Rebuilding a journal verifies each backup before writing to a new path.

## Reopening and recovering reviews

The [public replay archive](https://github.com/nazeeh111/SpecTrace/releases/download/v0.2.0/SpecTrace-0.2.0-replay.zip) contains 11 standalone decisions and three ordered U4 journal entries. After checking the asset against the release checksums, extract it into a fresh directory and use the installed command there. This reference head is separate from the archive.

```sh
spectrace recover trigger-journal.json restored.db --head d2706b3447fa3e86ad2bdabccaa8ad9413981f5b21cb30cbd0eee69658fdc984
spectrace history restored.db sync
spectrace replay corrected.replay.json
```

The expected progression is supported, unknown while E1 is pending and failed after review. On the final entry the 10 ns budget falls 1.5 ns short.

`spectrace replay original.json --against current.json` checks the old proof, compares full input scopes including uncited material and computes the current decision. Historical verification by itself establishes the result on the saved snapshot only. A stale scope invalidates the relevant role even if no previously cited row changed.

The journal numbers revisions per position. Its backup includes ordered envelopes and the final head. For recovery, compare an independently retained head using `spectrace recover backup.json restored.db --head SHA256`. A different head, reordered record, invalid hash or irreproducible current-engine decision stops recovery. Older-engine envelopes remain archival records. Reproduce them with their original version before relying on the old result.

The append path checks the current journal head. To prevent a stale writer from winning a race, pass `spectrace check CASE --journal DB --parent HEAD`. Restoring support by reopening a superseded scope or withdrawing a restriction requires a new signed-off decision naming the latest head, using `spectrace attest CASE candidate DIGEST --reviewer NAME --reason REASON --after HEAD -o REVIEWED`. Inspect the newly applicable and withdrawn material before doing this. Only a journal containing the later evidence can detect a rollback. A standalone offline file cannot know which other records exist.
