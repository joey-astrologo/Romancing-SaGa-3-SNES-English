# Buttercup · Battle move titles

[Search records and compare screens](../work/buttercup/index.html) · [ROM](../build/latest-build/RS3-English-Buttercup-ExHiROM.sfc) · [IPS for Japanese v1.1](../build/latest-build/RS3-JP-v1.1-to-English-Buttercup-ExHiROM.ips) · [Evidence](../work/buttercup/verified.json)

The private 8 MiB ROM extends [Cornflower](cornflower.md). The title shown while a move executes is covered across 256 player skills, 256 enemy skills and 64 formation moves. There are 387 distinct labels. The 576 rows include shared attacks, defaults and placeholders. Their presence in the table does not establish that all are reachable. The command list, spoken announcements, help, awards and army interface are separate.

[The builder](../tools/battle_moves.py) checks FD:27C0–3E3F against the original records and reuses the approved Bold renderer. It checks each stored pair of tile rows and both row pointers. [The shared routine](../asm/battle_moves.asm) reads ten-byte descriptors in 4E and uploads the masks from 77 and 78. It runs through C2:CC41 and C2:CC78. Unrelated calls retain the previous renderer. The [editing log](editorial.md) lists exceptions, including the SFC Corpse Moss entry that would be mistranslated by a slot-only match.

Eighteen left and five right assisted cases use the forest checkpoint. Only the move name pointer changes in the fixture. Each check compares the full 2 KiB staging buffer and all visible letter pixels. A separate Defend replay uses the unmodified party. During 1,500 frames, all ten combat state transitions agree in order and content with Cornflower. The last occurred four frames earlier. The final party and inventory match except for four extra ticks in the play clock and the same advance on the input clock. This comparison ends after the first fight. Later random encounters, full routes and hardware remain deferred.

[13 checks](../work/battle-moves/checks.log) passed. Run `python3 -B -m unittest tests.test_battle_moves tests.test_battle_targets` for the focused tests and `python3 -B -m tools.buttercup` to reproduce and verify the build and report. ROM 981749b5 and IPS 52481080.
