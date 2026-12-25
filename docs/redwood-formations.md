# Field formations for one through six members

[Paired screens](../work/redwood-formations/final/index.html) · [Results](../work/redwood-formations/final/results.json) · [Earlier two-member study](redwood-formation.md)

The expanded private trial draws all 21 ordinary field formation records, including the two preserved choices from Myules. These records represent 16 distinct English names. The list, caption and active placement label keep Steam's spelling and capitalization. The highest-resolution text here is the separate field menu summary. Formation itself runs at 256 × 224.

| Party | SFC slots | Steam system prefix | Evidence |
| --- | --- | --- | --- |
| One | 31 | 285 | [Katarina](../work/redwood-formations/final/one/trial/1380.png) from a controller save. Selecting the only row returns to the same list. |
| Two | 29–30 | 286 | Both [Souffle routes](../work/redwood-formation/balanced/index.html) rerun with the new layer. |
| Three | 24–26 | 287 | [Reduced roster](../work/redwood-formations/final/n3/trial/1380.png), all three choices. |
| Four | 16–19 | 288 | [Reduced roster](../work/redwood-formations/final/n4/trial/1380.png), all four choices. |
| Five | 0–10 | 289 | [Reduced roster](../work/redwood-formations/final/n5/trial/1380.png), the four initially known choices. |
| Six | 0–10 | 289 | [Julian's saved party](../work/redwood-formations/final/six/trial/1380.png) with four known choices. A second run [unlocks all eleven](../work/redwood-formations/final/n6/trial/1380.png) and selects each in turn. |

The formation name lookup uses the original Japanese slot at FD:0000 plus ten times the slot index and the corresponding Steam record, numbered from one. D7:E5B8 supplies the list pointers. A six-member party uses the five-person table with one reserve. No new six-person label is introduced. The special formation path selected by F4A2 bit 2 and battle or tournament screens remain outside this study.

## Frame sizes and timing

The [overlay](../tools/redwood_formations.py) requires the two-member trial `0e59c347`. Its SHA-256 is `660491b0f0542b34fea94f75ea4df944b0d0322362ac71d768c3638e35a82e1f`. The three JSL sites at C2:E66E, C2:E71B and C2:E77C now call [5A:7000](../asm/redwood_formations.asm). Other requests fall through to the existing 5D:A280 helper. The new allocations end at 5A:CC7F. The builder checks the entire 5A:7000–DFFF mirror against the stock image.

List rows remain in their native window. Several original kanji names allowed as little as 32 pixels for the active label and 104 for the caption. The English versions of Rising Phoenix, Genbu Stance, Seer's Focus, The Dragon and Tiger's Ferocity use the existing Free For All panel dimensions of 104 and 176 pixels. The widest text reaches 86 and 172 pixels. See [The Dragon before](../work/redwood-formations/final/n6/base/4380.png), [after](../work/redwood-formations/final/n6/trial/4380.png) and [its heading](../work/redwood-formations/final/n6/trial/4530.png).

Changing the original width measurement cost a frame when cycling the unlocked formations. The final trial leaves those calls alone. The helper extends only the visible ends of the affected frames in the staging buffer. It preserves the lower half of the shared border tile where the list begins. The clock allowance accounts for the skipped Japanese glyph, strip length and the number of additional border tiles.

## Evidence and limits

The [cycle driver](../tests/mesen/redwood_cycle.lua) uses a saved party at startup. On assisted passes only, frame 710 sets either the smaller party count and valid initial order or the learned-formation flags. The remaining operations use controller input. These passes establish rendering and selection behavior for the supplied parties. They do not prove recruitment or learning conditions. The [initial probe](../tests/mesen/redwood_formations.lua) also traces original name reads and native widths.

* All eight comparisons match across 22,888 state samples, 40,793 brightness writes by value, frame and line, and 530 calls or returns by frame and registers. Maximum measured timing differences were 196 master clocks on the new routes and 1,228 on the two-member fallback. Direct page data matches with separate digests for the interrupted PC at 09FA–09FC. SRAM is unchanged.
* The verifier reconstructs the translated strips, native borders, and any surviving VRAM after exit. It compares every byte of 164 paired video and party snapshots including the two earlier routes. For the six added routes it also checks the visible Bold pixels, palette and sprite data. Mesen can sample a walking sprite at a different animation phase in screenshots, so surrounding graphics checks use the frame's actual video memory.
* The eleven-row list leaves a row of tiles in inactive VRAM on exit. The game also reuses bytes of the tenth row for hidden sprite slots 80–127. Each byte is checked against the matching side's preceding tiles at VRAM byte offset 6C40 with Y forced to F0 and small sprite flags clear. All other sprite data agrees. The inactive bytes differ with the language, while the sprites remain hidden.

Run `python3 -B -m unittest tests.test_redwood_formations` to recheck. To reproduce, use `tools.redwood_formations.replay(folder)` followed by `tools.redwood_formations.gallery(folder)` with an absolute path. The two-member retests reuse the earlier English control recordings under `work/redwood-formation/balanced`.
