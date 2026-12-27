# Plum · the Vanguard ambush and the Pidona smiths

[37 comparisons and the source table](../work/plum/index.html) · [Verification](../work/plum/verified.json) · [Progress](../work/cumin/progress.html#pace)

The private image adds 34 distinct Steam records in 24 events. The seven extra workshop helpers carry labels and earn no separate event credit. Mesen uses assisted entry for all 30 paired cases.

## Night watch

The early watch runs in a stand-in room. The attack transfers to the actual inn. Six traces cover the four party replies, the solo bypass and all five challenges. The original BB4 helper contributes only Japanese sentence endings. Check its expanded text against each protagonist’s Steam record before replacing it. The battle handoff, 256 quest bytes, manual advances and all timed holds agree. The retreat fixture enters 03B after combat at the AD test and stops before the window closes. These tests cover 24 English screens.

## Pidona

The two menu loops still use their original commands and addresses. The product calls now point to 970 and 971. The cancel line calls 972 and skips the three remaining bytes. Everything from the menu confirmation through the overlapping table stays intact, including the unusual seventh entry described in [the archive notes](event-tail.md). Tests cover menus of one, two, four, five and six entries. No assumption about an absolute six-row limit is needed.

The original comparison command reads through a pointer. In a menu the pointer is EF01. Once selected it is EF00. The first trial compared the wrong data and had blank rows. Reading through the correct pointers made the later armor list appear 177 frames later. The final [label lookup](../asm/smiths.asm) reaches it 15 frames later. The lookup extends the last rejection in Taftan’s 4F 5C handler at 6B:0F3D. It checks bank 46 and six exact cursor and limit pairs. Only then does it scan the comparison lengths locally using the current title in EF00 or the selected item in EF20. Older paths keep their original destinations.

The [probe](../tools/smiths_gate.py) checks all 256 inputs at each of six entries, all other banks, adjacent addresses and limits, and six prior dispatches. All 3,096 pass. Item checks cover 18 weapons, 23 pieces of armor and the material calls for 22 recipes. The entry for an armor project using the same material as a weapon still matches its own product.

The 23 paired workshop cases cover 42 English screens, including Nora changing teams, the other smith starting a Falchion, consuming materials, missing materials, projects in progress, full inventory, delivery and cancel. They compare the choices, calls outside the label helpers, quest flags and all 336 inventory and currency bytes. Cancel tests stop at the original 43 command. Completed items and one material acknowledgement need an extra advance. Check both shop locations and the order in which projects become available during Phase 7.

## Apricot scan

* 4F6 retains the [original fare digits](pidona-port.md). Keep the approved aligned price column.
* 490 and 492 have [unused speaker fallbacks](cumin-travel.md). 469 has English branches for Julian and Sarah. 553 has [seven forms of the apology](foxglove.md) and the ordinary Thomas path bypasses the exchange. Retain these for a final caller audit.
* Of the original direct B32 callers, only 4D0 still contains the pair in its selected body. The [Myules script](rosemary-pub-party.md) tests Robin and the Minstrel before the short reply. Check indirect entries before closing this item.
* No additional dialogue credit comes from these byte matches. Check the remaining native chest, door and greeting commands separately.
