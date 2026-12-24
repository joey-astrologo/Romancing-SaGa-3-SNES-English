# The Tornado challenge and more room for dialogue

[Compare the screenshots](../work/camp-next-review.html) · [Builder and replay](../tools/camp_next.py) · [CPU dispatch](../asm/camp_next.asm) · [Tests](../tests/test_camp_next.py)

The separate trial builds on Roster and translates the question that precedes “I've been called that.” in the war camp. The three lines share one 144 × 48 window. The first input pause separates line 61038 from 61059. The Japanese animation and movement commands between them remain intact.

| Steam line | Text as drawn | Width including outline |
| --- | --- | ---: |
| 61038 | Halt! | 26 px |
| 61059 | Are you not the man known | 144 px |
| | as the Tornado? | 87 px |

“Halt!” takes two blocks plus a one-frame skip. The first pause and the following newline keep their original timing. The question wraps automatically at the full row width. It takes 15 draws where Japanese used 14. That last draw delays the start of the second wait by one frame. A tap confined to that frame could behave differently.

## Normal play

The four Snes9x comparisons start at power-on with blank FF saves and controller input only. Both Julian schedules give the same result. The delayed A pulse case changes a later interaction.

| Protagonist | First wait | Roster question wait | Trial question wait | Both resume |
| --- | ---: | ---: | ---: | ---: |
| Mikhail | 6,993 | 7,048 | 7,049 | 7,081 |
| Khalid | 24,063 | 24,118 | 24,119 | 24,151 |
| Julian | 26,313 | 26,368 | 26,369 | 26,401 |

The verifier compares all 71,020 paired samples, including the moved script positions and the single extra draw. Of 51 screenshot pairs, 39 are byte-identical. Only the upper dialogue area changes in the other twelve. This includes the shot where the question remains visible over the next speaker’s reply. The first frame contains 138 white text pixels, and the completed window contains 1,141. Both match the Bold masks exactly.

Three assisted Mesen pairs redirect an interaction in Katarina’s room to event `852`. The game opens the window on the lower part of the screen there. The first pause starts at 11,714, the newline at 11,862, and the trial’s second pause at 11,890. Both images resume on 12,042. Tile maps and patterns are checked at 11,726 and 11,902. The remaining captures match their controls, including the later [Loanne](camp-loanne.md) and [Monika](camp-guard.md) substitutions.

## Storage layout

The three original 8 KiB pools had only 349 bytes free in total. Four additional KiB are available in three bank-local regions. The new [marker dispatcher](../asm/camp_next.asm) runs only when a cursor in E1, ED or EF is outside the original pool. The existing two out-of-range branches now reach a four-byte jump at `ED:FE74`. The new code occupies part of `E1:5900–59FF`, followed by a 512-byte bitmap at `E1:5A00–5BFF`. The original in-range path keeps its instruction sequence.

Event `636` moves intact from `ED:6000` to `E1:AA00`. Event `852` starts 61 bytes earlier at `ED:65B8`, preserving the end pointer and every address from the second wait at `ED:6853` onward. This keeps the live Loanne command at its verified address. The vacated prefix is restored to FF. Use the directory and individual free intervals when planning subsequent edits. The report’s `used` values are byte totals and ED now has space at both ends. The builder computes `script_gaps` from the directory in file offsets and byte counts. It rejects any occupied gap, overlap or script crossing a region boundary.

| Free interval, inclusive | Bytes |
| --- | ---: |
| E1:7F65–7FFF | 155 |
| ED:6000–65B7 | 1,464 |
| ED:7FF3–7FFF | 13 |
| EF:7F4B–7FFF | 181 |
| E1:AFF5–AFFF | 11 |
| ED:5C00–5FFF | 1,024 |
| EF:8800–8DFF | 1,536 |
| **Total** | **4,384** |

The builder checks the unmodified game’s known tables and script bounds, the parent’s audited writes and the candidate FF runs. A separate [read and execution watch](../tools/camp_space.py) covers the new locations and their HiROM mirrors on the previous Roster cartridge during the assisted camp and Robin routes. The watch recorded zero accesses over 16,500 camp frames and 14,940 Robin frames. Tests on specific routes cannot prove the space unused throughout the game.

The CPU sweep checks 3,072 selectors, 24,576 primary script positions and 4,096 extra positions. It tests both edges, excludes WRAM lookups and checks mode 16. A disposable image sets 1,784 patterned marker bits across the extra regions to exercise unused addresses. The actual image uses 1,151 primary and 64 extra markers. A separate assisted replay follows Robin’s event into `637`, checking 1,041 interpreter records, all 64 moved draws and 21 identical tile captures. Background animation can differ between runs.

## Reproduce

```sh
python3 -m unittest tests.test_camp_next
python3 -m tools.camp_space
python3 -m tools.camp_next
python3 -m tools.camp_next --recheck work/camp-next
```

Fresh runs print the locations of their private output directories. Use the chosen replay directory for rechecks. The Roster control starts with `59f9c206` and the separate trial with `4d7160f0`. No preview files are replaced.

Integration uses `camp_next.build(roster)`, `camp_next.cursor_map(trial)`, `camp_next.run_variant(root, roster, trial)` and `camp_next.verify(root, roster, trial)`. The 99 ordinary passages are unchanged. With two live lookups and these two shared-window lines, the preview has 103 translated passages, 52 selected scripts and 1,215 markers.
