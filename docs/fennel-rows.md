# Fennel · Loanne throne room commands

[Paired shots on Fennel](../work/fennel/fixed/rows/index.html) · [Independent run on Dill](../work/fennel/single-rows/index.html)

The same controller inputs reach the throne fight in event B4A, first with the original command panel and then with ten Steam titles. The two Masquerade records correspond to different lists. The shorter list shows Moulin Rouge on row two. Learning Blunt Strike moves Moulin Rouge down one row. Khalid's earlier Demilune code handles row four, so it misses row five once he knows Knee Split.

| Actor | Title | FD source | Steam slot | Row | Bold advance |
| --- | --- | --- | --- | --- | --- |
| Khalid | Knee Split | 2860 | skills 16 | 4 | 55 |
| Khalid | Demilune | 28EC | skills 30 | 5 | 47 |
| Mikhail | Estoc | 0410 | items 50 | 1 | 31 |
| Mikhail and Katarina | Lightspeed | 2B6C | skills 94 | 2 | 58 |
| Mikhail | Snake Shot | 2B8A | skills 97 | 3 | 60 |
| Mikhail | Feint | 2B62 | skills 93 | 4 | 28 |
| Katarina | Masquerade | 04E8 and 0420 | items 77 and 52 | 1 | 63 |
| Katarina | Blunt Strike | 2950 | skills 40 | 2 | 65 |
| Katarina | Moulin Rouge | 29C8 | skills 52 | 2 or 3 | 70 |
| Katarina | Alarm | 2BD0 | skills 104 | 3 | 31 |

The local slots database ties each unchanged eight- or ten-byte record to an exact Japanese and English match. The reader checks event, bank, pointer, actor, row, panel width and record length. The width and printed origin remain native. Text starts at x 32 with the existing Bold outline, left rail and checkerboard. No abbreviation was needed.

## Timing and limits

The call at C2:380F still goes to 5D:4100. Its fallback at 5D:4177 redirects to 68:8600. The lookup and masks use checked portions of the mirrors at 68:8600–94FF and 68:A400–A8FF. Outside the throne fight, the reader repeats the original width comparison and rejoins EA:0EE9 with the saved registers and flags intact. An earlier version skipped the special handler for some narrow spell panels. The Water of Life test exposed a one-frame difference in the transfer. The corrected path restores the transfer frame. The [six timing comparisons](fennel.md) cover the remaining within-frame differences. The late B4A branch skips staging one single-byte Japanese glyph. It advances the temporary origin by one complete glyph, restores the length and origin and copies the two tile rows into the existing buffer. The wait accounts for the measured skipped glyph and the length of the two block transfers.

A first experiment that always added a copy after the native draw shifted Mikhail's handoff by one frame. Trying the same labels outside the throne room also shifted the opening campaign or event B49. Those experiments were discarded. The accepted trial leaves the earlier learned lists and battles outside B4A alone. This is partial coverage of all possible party positions and skill orders.

## Evidence

The standalone overlay produces eda79fe6 from Dill b617e791. The joined check compares story 64f0fc91 against c6d7e876 before the additional mastery panel. It shares the latter recording with the separate mastery check. The 76,480-frame cold Snes9x runs agree on inputs, turn owners, battle counters, party, names, locations, event progress and results through the reunion and B69. All 11,137 video samples from 65,344 through 76,480 were compared. Only 403 frames in 15 list windows changed. Tests compare the ink of all visible rows to independent Bold masks, including the first eight scanlines of row two on the taller menus' first reveal. The remaining pixels outside each affected panel are checked exactly.

The command overlays do change CPU phase. Across 24,851 field samples, 5,974 full-memory hashes differ. These include temporary glyph addresses, the altered command buffers, stack contents and sampling differences during rendering and clearing. Single-frame differences also occur as the game returns to the field. The emulator state file at the reunion has different phase and sound data. The replay manifests pin both complete sets of video, memory, boss, turn and field evidence. The standalone pair and the corresponding Fennel pair agree byte for byte on these records. The comparison makes no claim about unobserved input schedules or other emulator cores.

Run with local ROM, Steam database and Snes9x fixtures. Use a fresh directory for a new capture.

```python
from tools import fennel as f, fennel_rows as m
root = m.ROOT / 'another-pair'
a, b = f.read('story'), f.read('no_mastery')
m.replay(root, a, b)
print(m.verify(root, a, b))
print(m.gallery(root))
```

Run the tests with `python3 -B -m unittest discover -s tests -p test_fennel_rows.py`.
