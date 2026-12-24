# Rowan cartridge recovery

Earlier builds placed English masks and routines inside runs of FF. The game uses some of those bytes for opaque sprite pixels, absent skill entries, blank map tiles and table endings. Startup and one room visit did not exercise every reader. Retain earlier builds as research controls only. Take a backup of existing saves before using a new build.

## What exposed the damage

- Julian’s forest route stalled when a new trial changed a compressed sprite. The [sprite scan](sprite-streams.md) identified eight other altered streams in Hazel. The current scan decodes all 256 streams and permits only the two reviewed English popup graphics. The working copy restores 13 occupied spans and moves 873 bytes to ED.
- The assisted first Spell page changed Wind Dart’s cost and icon on an early wallet trial. The sixteenth category search traverses the FF area after the shorter action lists. It found AA in an instruction at FE:38FF. Returning the full table to its original contents preserves the [native cost lookup](skill-linden.md), including what it does when a slot has no category. A number from an artificially equipped skill is not evidence of its normal cost.
- The native battle routine at FE:ED55 reads a list until FF. Lobo’s continuation consumed that terminator. Restoring it and moving the continuation two bytes forward keeps the relative branches intact. Another list uses the full word FFFF. The first trial only preserved one of its two bytes.
- A mass battle transfer loads graphics from EE. In scenarios 0A and 1C the map can display tiles that held Feint and Spit Venom. All 57,344 bytes from EE:0000 through EE:DFFF now match the supplied Japanese cartridge. The static check decodes 11 maps and follows 40 animation descriptors across 157 frames. Playing each scenario on its natural route is still pending.

## How the repaired layout fits

The [column packer](../tools/rowan_columns.py) places identical end and start bytes of adjacent 14-byte skill columns at the same address. It processes 566 columns within eight existing allocations. Each pointer still addresses a complete column. It leaves the CPU reader intact and compares all 456 records after following both levels of pointers. Its 776 reclaimed bytes hold four action strips, one item panel, two wallet fragments and five lists of pointers. [The relocation](../tools/rowan_tables.py) accounts for the additional lists, the final column and the shifted battle continuation.

The [additional watch](../tools/rowan_watch.py) covers 1,408 original FF bytes in E1, ED and EF. The room and forest routes recorded 592 and 1,361 positive controls respectively and no access to those candidate ranges. The menu watch and the 1,362-sample forest check remain independent. These route checks cannot prove that every unused byte is safe. Keep the [native data checks](../tools/rowan_audit.py) and direct comparisons with the stock cartridge when extending the layout.

The ledger has six small script gaps totalling 209 bytes. The largest is 88. The next full camp script needs 643 bytes before translation. Keep the [expanded experiment](rowan-expansion.md) separate while hardware results are pending.
