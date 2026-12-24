# Ellen, Sarah and Monika leave the war camp

[Six paired routes](../work/camp-original/index.html) · [Word spacing](../work/camp-original/spacing.html) · [State and frame report](../work/camp-original/results.json) · [Checker](../tools/camp_original.py)

The three departures in events 855–857 passed on map 24F with an edited name of Luna and again with WWWWWWWW. All 22 departure screenshots matched their counterparts on the earlier Juniper image. This includes the moving “Okay, Sis!” reply. The results cover the original-map task independently of the remaining dialogue adaptation reviews.

## What the new captures add

The [original translation checks](camp-literal.md) used a redirected interaction in Mesen. The [Juniper name runs](juniper-names.md) already reached the camp through the forest on five of these six schedules. The missing case was Ellen as Luna. The earlier natural captures also lacked the brief moving reply in Sarah’s branch.

The paired controls use Juniper `cb569a30`. Ellen as Luna was recorded from scratch. Both Sarah controls were repeated with one additional screenshot. Their full traces and every previously available PNG matched the archived runs exactly. The three other controls reuse the original recordings. The six new recordings use the combined shop prototype `c953c0a0`. No dialogue, menu heading or cartridge bytes were changed by this check.

Snes9x starts with a blank save. Controller inputs select the protagonist, type the new name, cross the forest, finish the mandatory encounter and enter the council on map 24E. The two keyboards clear their default names differently. A separate exploratory search used temporary checkpoints to find waits that avoid additional encounters. All reported recordings start from power-on without a checkpoint, RAM edit, altered flag or event redirect. The different forest waits and the earlier dialogue changes make the absolute arrival times unsuitable for a speed comparison.

The checker verifies the typed and profile screens, all 23 substitutions per route, the exact choice in 853, the original position at (560, 216) on 24F, text markers and wait order. It checks the return to 42:0D8B and the move to (96, 1008) on map 253 through B35, B3A and B3E. The following frame numbers are from the shop prototype.

| Hero | Keyboard | Event | Entry | Return | B35 | Final addressed name |
|---|---|---|---:|---:|---:|---|
| Ellen | Luna | 855 | 28798 | 29019 | 29342 | Sarah. |
| Ellen | WWWWWWWW | 855 | 29278 | 29499 | 29822 | Sarah. |
| Sarah | Luna | 856 | 27749 | 28067 | 28390 | Luna! |
| Sarah | WWWWWWWW | 856 | 28679 | 28997 | 29320 | WWWWWWWW! |
| Monika | Luna | 857 | 30686 | 30817 | 31139 | Brother. |
| Monika | WWWWWWWW | 857 | 29336 | 29467 | 29790 | Brother. |

Aligned at branch entry, all 1,340 paired frame samples matched through the end of the departure script, including the script and substitution cursors, map, position, name bytes and depth. This comparison covers the recorded fields. It does not establish that every byte of game state was identical.

## Text and spacing

Ellen calls out to Sarah, even after the player edits Ellen’s name. Sarah’s branch takes the keyboard name and skips the default punctuation marker. Monika addresses her brother. Her own edited name appears earlier in the council and guard order. The last rows measure 32, 27, 74 and 43 ink columns respectively for Sarah., Luna!, WWWWWWWW! and Brother. All four have a single blank column between glyphs, including before punctuation. The moving reply matches its 51-column Steam mask twelve frames after 42:4B4C in both versions.

The earlier events still show differences in the gaps around a live name. The measurements below count completely blank columns between the two words. The [illustration](../work/camp-original/spacing.html) uses the current glyphs with the second part of the row moved to leave five blank columns. The samples of default Monika are from Sarah’s route. Her name in the first two default rows has two columns between letters. The illustration keeps that internal spacing.

| Words at the boundary | Default Monika | Luna | WWWWWWWW |
|---|---:|---:|---:|
| Name before “further” | 4 | 8 | 9 |
| Comma after name before “I” | 5 | 5 | 6 |
| “of guarding” before name | 6 | 6 | 6 |
| “Guard” before name in 853 | 5 | 5 | 5 |

No new layout choice was applied. Native Japanese edits, other name lengths and other emulators remain outside this comparison.

## Recheck

Run `python3 -B -m unittest discover -s tests -p 'test_camp_original.py'`. With the local source data and archived controls, run the following from the project root.

```python
from tools import camp_original as c, rowan_build

base = c.names.juniper_tavern.expanded(rowan_build.build())
image = (c.shop_join.ROOT / "test.sfc").read_bytes()
report = c.verify(c.ROOT, base, image)
```

For fresh captures, call `c.capture(root, base, image)` then `c.write(root, base, image)` with an empty directory. This starts at most two workers, records the six shop routes and three supplemental Juniper controls, and uses the archived Juniper traces under `work/juniper-names/cb569a30/runs`.
