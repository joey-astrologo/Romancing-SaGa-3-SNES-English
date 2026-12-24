# Spear and bow Skills

Ridge adds 35 English names to the equipped Skills list. All 35 match their Japanese remaster names exactly. The help text adapts the SFC and remaster descriptions to the existing line breaks. Quick Nock has the tightest line with 61 of 64 pixels in use. The original turn order and cost logic stay intact.

| Group | SFC IDs | New names | Descriptions | Lines | No SFC help |
| --- | --- | ---: | ---: | ---: | --- |
| Spear | 111–128 | 18 | 13 | 24 | 124–128 |
| Bow | 130–146 | 17 | 13 | 25 | 143–146 |

Sweep at ID 110 already has English text. ID 129 is a placeholder with no remaster match. Neither gets a new record. The nine slots without SFC help still clear the description panel. These menu edits do not change battle commands, attack announcements or learning.

## Storage and rendering

The entry point checks the 64-byte [Summit reader](tech-more.md) and changes its first comparison to jump to EB:0774. The new lookup checks source addresses and cell counts. Other ranges resume the earlier comparison, while unmatched records use the original fallback. The existing [spell renderer](spell-list.md) draws all new labels. This keeps the C5 menu code and the [Skills detail headings](tech-heading.md) unchanged.

The table at E2:6ECC contains 84 eight-byte records pointing to 78 distinct Bold masks. Identical help lines share strips. Packing the larger masks first into the smallest available space uses 9,996 bytes in 33 areas. The 91-byte lookup and 672-byte table bring the total to 10,759 additional bytes.

## Room graphics regression

A candidate placed four masks in the FF run at FC:F279. The Mesen replay for event 4C0 then showed stray pixels behind “Oh! I get it now!” All expected letter tiles were correct. The full-window pixel comparison caught the change. Repeating the test with selected edits removed isolated it to this run. A watch on the first 368 bytes recorded 491 reads beginning on frame 9,385. The [storage inventory](../tools/storage.py) now excludes the entire 391-byte interval. The four masks moved to EF:DCB5.

The [watch](../tools/menu_watch.py) repeats the assisted scene and checks for reads or execution in the new Skills allocations and their HiROM mirrors. The corrected run reads only the first FF at FC:F279 on frame 9,385. The verifier requires this read and zero accesses to all 39 new menu regions. The [corrected window](../work/ridge2/matrix/passages4C0/page9.png) is also subject to the original full pixel check. This verifies the route tested. Other untested maps may access other apparent gaps.

## Reproduce the checks

Run `python3 -B -m unittest discover -s tests -p test_tech_next.py` to rebuild the standalone trial, decode every mask, check its pixels and verify the parent and storage guards. For the Mesen comparison use a new capture folder.

```python
from pathlib import Path
from tools import summit_build, tech_heading, tech_next

base = tech_heading.apply(summit_build.build()[1])
image = tech_next.apply(base)
root = Path("work/tech-next-replay")
tech_next.replay(root, base, image)
print(tech_next.verify(root, base, image))
tech_next.gallery(root, Path("work/tech-next.html"))
```

Two cold boots follow the same inputs. The script changes only Khalid's equipped IDs in replay RAM, giving him five groups of eight entries. Each group is selected in order and wraps to the first slot. The replay includes Sweep and four existing sword techniques as controls. The original Japanese renderer showed corrupted graphics under some artificial combinations, including SFC 126, 127 and 128 in the first three slots together. The fixture spreads those entries across the page. It tests all 35 new entries and does not establish normal availability of every combination.

The verifier checks 299 trace rows including the frame of each draw, 102 staging writes and 45 paired screens. It matches the full character record, cursor movements, original red or black ink, Bold pixels, help and all surrounding pixels including icons and WP. The only allowance outside text is Khalid's three previously measured walking poses.
