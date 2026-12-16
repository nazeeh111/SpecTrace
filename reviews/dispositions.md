# Bounded engineering review

A fresh Codex reviewer with no parent conversation read the pinned core in [the return](core.md). Each finding was accepted. After verifying the original packet against its files, the lead made these changes and added independent reproductions in [test_verdict.py](../tests/test_verdict.py).

| Finding | Resolution | Probe |
|---|---|---|
| R1 | Reject cross-scope row targets before filtering. Global bans apply to both parts. | wildcard |
| R2 | Compare dimensioned guards as ranges. Mixed types, missing conditions and crossings withhold support. | guard, joint_modes |
| R3 | Validate dates and compare at the coarser precision. | supersession_date |
| R4 | Check authority, table context and column direction before accepting a guarantee. | bad_cell, board_cannot_authorize_device |
| R5 | Escape independent variable names before deriving offsets. | names_do_not_create_correlation |
| R6 | Screen contradictory supply and ground nets. | short_and_deterministic_replay |
| R7 | Bound the 30–70% rise with constant worst-case sinking leakage and round the time upward. | bus_leakage |
| R8 | Rank inapplicable restrictions below limiting margins. Recheck inventory during hypothetical changes and flag shared dependencies. | uncited_changes, false_counterfactual |
| R9 | Iterate pads deterministically. Compare canonical replays across all example transitions. | short_and_deterministic_replay, equivalent_all_transitions |

The check is specific to the reviewed version. A receipt records the scope someone inspected. It cannot detect a manufacturer notice missing from the input inventory.
