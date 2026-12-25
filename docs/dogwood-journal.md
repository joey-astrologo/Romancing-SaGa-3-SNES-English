# F03 · Active objectives and Steam titles

[All 36 records and live comparisons](../work/dogwood-journal/index.html) · [Machine-readable evidence](../work/dogwood-journal/results.json) · [Builder](../tools/dogwood_journal.py) · [Assembly](../asm/dogwood_journal.asm) · [Mesen driver](../tests/mesen/dogwood_journal.lua) · [Tests](../tests/test_dogwood_journal.py)

The Super Famicom list displays active objectives. Steam’s Adventure Log includes completed events, hints and separate chapters. Matching on a character or location can give away the result or remove a clue.

## Source comparison

The heading and footer share the 12-cell record at FD:FBEA. The heading reads 進行しているイベント, meaning “Events in progress”. The footer 続く indicates more rows. Steam system 690 says 冒険記, “Adventure Log”. Both original labels remain in place in this trial.

The 37 meaningful conditions at FD:FD46 point to 36 distinct 26-byte records at FD:4C40–4FE7. The first record has two conditions. The [existing selector fix](sycamore-events.md) also protects four trailing FF records. The audit reads the installed records, verifies the entire selector and text range against Japanese Rev 1, then compares the two labels and all 36 objectives against the local database. Unicode compatibility normalization, whitespace removal and treating the glyph ヘ as the particle へ give **zero complete Japanese matches** across 5,475 Steam strings including 429 log titles, plus 5,997 message records.

Four missing Japanese readings are local to this comparison. They come from the actual in-game text of [rows 1 and 6](../work/dogwood-journal/control/many/8460.png) for 227D 反 and 22A0 叩, [row 12](../work/dogwood-journal/control/many/8940.png) for 2362 億 and [row 18](../work/dogwood-journal/control/many/9240.png) for 23B5 青. The report distinguishes the ordinary row from the 18 entries shown by the assisted selection and the remaining table-only records.

| SFC slot | Meaning | Steam evidence and decision |
| --- | --- | --- |
| 00 | Baron Godwin’s rebellion | Log 12 adds the idea of news in Japanese. Its English title “Baron Godwin's Coup” keeps the subject. This is the sole display candidate. |
| 01 | Go to the marquis’s encampment | Log 9 “Onward to the Marquis” omits the location. Place 92 gives “Encampment”. |
| 03 | Search for Masquerade | Log 578 “Masquerade Retrieved!” reverses the meaning. |
| 0A | Gather Genbu mages | Log 458 “Seeking Genbu Mages” is a close candidate. Log 485 describes a later step. |
| 14–17 | Four, three, two or one Abyss Gate left | A common title would lose the changing count. |
| 18 | Defeat the monster at 氷湖 | Steam place 18 gives “Arctic Lake”. Log 332 gives “Success at Ice Lake” and implies victory. |
| 1E–23 | Follow a particular butterfly to the Fire Fortress | Log 535 “Path to Fire Fortress” loses all six directions’ identifying colors. |

The English glosses in the report explain the task. They are separate from possible Steam titles and are never installed. The lack of exact matches establishes a limit of the extracted tables. It does not establish the absence of other material in the remaster.

## Isolated trial

The seven-byte call at C5:7C6E dispatches to a private wrapper at 5D:E000. The original C5:DE2D reader still prepares all 26 cells. Only the first slot, selected through FD:4C40 with an active destination, receives the complete English Steam title. Its 112-pixel Bold advance fits inside the ten formerly occupied cells. The extra space is cleared. The trial uses the verified mirror for the wrapper and 640 bytes of replacement graphics at 5D:E100. No progress, numbering, event conditions, title records, persistent data, wait routines or palette code change.

The [ordinary run](../work/dogwood-journal/trial/normal/8520.png) starts from Katarina’s opening. The [blue example](../work/dogwood-journal/trial/blue/8520.png) temporarily sets flag 81 to 3 while building the list so the native selector returns zero distance from its upper bound. A [scrolling fixture](../work/dogwood-journal/trial/many/9240.png) selects 18 entries and restores the original progress bytes. It does not imply that these objectives coexist during normal play.

All three paired runs agree across 4,673 state samples, 96 row dispatches and 5,412 blanking transitions by frame and scanline. The extra copy takes roughly 26 scanlines of CPU work on the first row. On the ordinary visit the original render reaches the wait at line 104 and the trial at 130. The 18-entry case reaches it at 107 and 133. Each uses the original upload frame. Timing within a scanline can differ.

Each title capture checks 526 Bold ink points at both output scanlines. The five complete VRAM comparisons permit changes only to the first ten cells while the title is present. After scrolling it away, both VRAM images match the control exactly. The field return uses complete previously recorded torch frames. Hardware remains untested.

## Reproduction

Run `python3 -B -m unittest discover -s tests -p test_dogwood_journal.py` for local evidence. To create a new private comparison in a fresh directory, run the following from the project root.

```python
from tools import dogwood_journal as j

base = j.PARENT.read_bytes()
root = j.ROOT / "repeat"
j.replay(root, base)
print(j.report(root))
```

The builder pins the Dogwood parent `04c3d7f7` and the private trial `c99be607`. Nothing is staged or exported.
