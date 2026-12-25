# Leaving a companion at the Myules pub

[Compare the member menu and Tatyana’s answer](../work/tarragon-party/paired/index.html). [Play the two timing options for Robin and Minstrel](../work/tarragon-party/larger/pace/index.html). These are separate local experiments. The first covers the shared list and Tatyana. The second adds two replies only at Myules.

## The shared list and Tatyana

[The builder](../tools/rosemary_pub_party.py) starts with the shared pub trial on Rosemary, SHA-256 `d621d2ee3397d213145a8dd2c942b6c1f6072f9e0ce4634057181b17ee3cccc0`. The centered trial is `3a8fa6b25665a42ef1477af68619acccc52d31461e2f06131adb8109a52a424b`. The two new directory entries use 12 new Bold markers. Each end is exclusive and owns a zero lookahead byte.

| Event | Location | Steam | Change |
| --- | --- | --- | --- |
| B2D | 53:54D8–552D | 16008 | “On second thought...” uses seven blocks. The original menu confirmation, branch table and removal logic follow. |
| B2E | FC:C636–C666 | 16035, 16040, 16045, 16050, 16055 | The five existing member commands read the live name and retain the original newline. The event itself stays in place. |
| B32 | 53:5360–539B | 16146 | “No way!” uses five blocks in the small automatic bubble. The earlier Robin and Minstrel branches keep their original Japanese bytes. |

The [name reader](../asm/rosemary_pub_names.asm) handles only depth-three name substitutions from B2E called by this B2D. It checks the saved script banks, return addresses, limits, party slots and actual Japanese buffer. A different caller falls back to the prior renderers. Typed English names follow the existing keyboard path. The code and table use 69:1000 and 69:1200. The masks fit four separate mirror gaps between 69:1B80 and 69:4980. The installer rejects directory conflicts, altered mirrors, occupied marker ranges and potential long-address references to those areas. These checks cannot exclude all indirect reads.

Slots 0–41 use Steam spellings from the character table. Each slot uses the member’s current name ID, so the two Robins and all eight dessert aliases work. The native Young boy and Minstrel names each consume just two Japanese glyphs. The renderer adds two and one temporary blank cells respectively in the scratch buffer at 7E:D56D, extending only the active text limit. Party and save bytes stay unchanged. The other 40 names use their original draw counts.

The first experiment replaced the instruction at 53:7A16 before a palace bank check. It altered the first B6B memory digest at 16,984 and missed Tatyana at 19,651. That image was rejected. In the working version the branch operand at 53:7A15 sends shallower misses to an identical fallback in the gap at 53:7A05. The bank comparison at 53:7A16 stays intact. Only a depth-three miss reaches the new jump at 53:7A1D. The full power-on field trace, including the WRAM hash, now matches through 22,907.

### What the replays prove

* Both power-on routes use the same 23,400 controller frames. Katarina recruits Souffle and reaches B2D at 22,908 and B2E at 22,909. The complete menu waits at 22,926 before translation and 22,929 after it. The same A press selects Souffle. The original 4D0 opens the bubble at 23,212 and calls B32 at 23,217.
* Tatyana’s reply stays fully visible for 38 frames, about 0.63 seconds. English ink covers columns 68–107. The frame spans columns 30–145, leaving 38 pixels on each side. The extra block moves the complete line and the end of the action one tick later. Control returns at 23,327. Both characters remain in the party with 2,100 aurums.
* Two checkpoint pairs test Down followed by A on the cancellation row and B directly. Both release the player at 23,023. The remaining 17 pairs temporarily change the roster at 22,889. Nine lists cover every name ID, including a six-character party. Five more test typed I, Li, Luna, Katarina and WWWWWWWW in a member slot. The menu excludes the party leader in normal use. These synthetic cases check the keyboard display, not recruitment. All live labels and the cancellation row start at the same text origin. The verifier compares the complete foreground and selection colors.
* Three assisted outcomes show Robin and Minstrel refusing and Ellen successfully leaving. The ordinary dismissal reaches B36 and B3A, then returns control at 23,305 with one party member and unchanged funds. The 20 comparisons provide 51 screenshots per cartridge. All measured inputs, map positions, party digests, names and randomizer samples agree. Text cursor, call depth, temporary name buffer, full WRAM digest and Tatyana’s one extra tick are checked separately.

## Optional larger window at Myules

The two longer Steam replies clipped in the stock single-row window. [The localized variant](../tools/rosemary_pub_wide.py) changes only Myules event 4D0. It tests the original ally ID, using the native nine-column, three-row preset 23 for Robin and Minstrel. Each reply uses two centered rows. All other allies retain preset 26, the small bubble, and the call to B32. The original window close and walking sequence follow. Other towns still share the B32 Japanese lines for Robin and Minstrel.

| Speaker | Steam | Full English | A, native timer | B, more time |
| --- | --- | --- | ---: | ---: |
| Robin | 16132 | Not in your wildest dreams! | 38 frames | 134 frames |
| Minstrel | 16139 | I insist on staying. | 37 frames | 101 frames |
| Tatyana | 16146 | No way! | 39 frames | 39 frames |

A uses SHA-256 `853437f30c23c05d2b78633feaaf98e58ef05a595d6141f1a4b38082584849b0`. B uses `985f200fcbf44d770c8b7ef1300b1e921bf18826c7e17bd95d1d37cc7d41881e`. Only two timing arguments in the script differ between A and B. B uses `2B 40` and `2B 30`. Both versions add one selector and 19 markers. The script occupies 53:5590–563E, its zero lookahead is at 53:563F, and 4E1 begins at 53:5640. The original 850 allocation at 53:5400–5494 stays untouched. Three Japanese text patterns resemble long calls to 53:5605. One earlier data pattern resembles a call to 53:5623. The guard requires original bytes in all four places and their mirrors.

Adding the local branch changes the timing of Tatyana’s answer slightly. It starts two ticks later and stays visible for one extra frame compared with the centered trial alone. All nine sampled pictures on the power-on route still match. Control returns at 23,330. The 17 comparisons outside 4D0 retain identical complete traces. Robin and Minstrel finish at 23,430 and 23,399 under B. Robin is still moving when the shorter branch recording ends at 23,399. The separate timing recording runs to 23,499 and confirms the return in both cases. No extra buttons are sent. Both characters stay with Katarina, party state and the randomizer agree, and the map position matches. The later dismissals can change the background animation phase.

The [timing check](../tools/rosemary_pub_pace.py) records 222 actual video frames for each of 12 assisted checkpoint runs. It verifies the exact frame interval where the complete text is visible, both line masks, and the return to the field. The [main check](../tools/rosemary_pub_check.py) also measures every live member substitution. Separate Mesen probes compare all 3,072 directory lookups and 229,379 routing samples for both the centered and B versions.

## Reproduction

Run `python3 -B -m unittest tests.test_rosemary_pub_party`. With existing shared pub recordings under `work/tarragon/pub`, use the following commands to make a new paired recording.

```python
from tools import rosemary_pub_check as c, rosemary_pub_pace as pace

base = c.d.parent()
center = c.d.build(base)
repeat = c.d.ROOT / 'repeat'
c.record(repeat, base, center)
c.verify(repeat, base, center)
c.gallery(repeat)

trial = pace.w.matched(center)
pace.record_b(repeat / 'B', center, trial)
pace.verify_b(repeat / 'B', center, trial, reference=repeat)
```

The separate timing movies reuse the original paired checkpoints at `c.ROOT`. Use `pace.record(folder)`, `pace.verify_movies(folder)` and `pace.gallery(folder)` in a fresh folder.
