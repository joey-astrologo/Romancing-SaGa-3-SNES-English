# Hiding Katarina’s gear

[Before and after](../work/poppy-gear/final/index.html) · [Menu choices](../work/poppy-gear/final/index.html#decision) · [Measurements](../work/poppy-gear/final/results.json) · [Clover](clover.md)

Poppy adds nine Steam records in five scripts, bringing the emulator trial to 589 records across 214 scripts. The game uses shared event calls for the explanation and menu. The room’s own event still sets the location after the player chooses to hide the equipment.

| Event | Steam | Purpose |
| --- | --- | --- |
| 404 | 62436 | The pickle jar is already full |
| 409 | 62479 | Someone can see the hiding place |
| 40A | 62500 | Katarina anticipates the arrest |
| 40B | 62520, 62527, 62529 | Hide items or keep them |
| 40C | 62545, 62548, 62550 | Retrieve items or leave them |

## Layout and timing

The Steam prompt measures 151 pixels against the small window’s 144. Using the existing wide preset gives 224 pixels and four lines. The first two pauses present the full explanation. A clear at the next page boundary keeps the prompt separate from the last sentence. The two choices fit below it. Retrieval uses the original smaller preset. The pickle jar’s Japanese record adds a line break after ten glyphs. The source check accounts for that difference when matching the SFC bytes.

The game scrolls the first visit and repeat visit differently. The translated script checks the same B2 condition as 40A and adjusts the wait on each path. Single-frame A presses at 12 offsets around each selection loop gave 25 accepted presses and 11 ignored ones, matching Clover. These values refer to the tested controller schedules.

| Selection | First frame in loop | First accepted press |
| --- | ---: | ---: |
| First visit | 10,702 | 10,704 |
| Repeat after keeping items | 11,070 | 11,073 |
| Retrieval | 10,953 | 10,956 |

The introductory text reaches the first manual pause two frames later and the second four earlier. The watched spot’s first warning is ready four frames later. The pickle jar’s last line finishes three frames later. Its original flag write now runs before the last three English tiles to preserve the frame of that update. The normal and repeat menu loops, item transfers and returns to movement match. The comparison checks the party and flag region at every recorded frame.

## Equipment checks

Six walks from power-on cover 59,472 frames per build. The jar in 25B and all three bedroom locations in 25F allow hiding and retrieval. The pickle jar and the watched spot decline. To reach the lower jar, approach the top jar, move right eight pixels, down sixteen and left eight before pressing A. The upper jar is event 403. The lower one is 404.

The 26 visits include button cancellation, changing direction on both menus, a repeat visit and three reading intervals. Three visits temporarily assign 408 to the upper jar. They test the fifth location flag without establishing the normal caller. The ordinary locations write 10, 20, 30 or 40 in hexadecimal to F4C3. The substituted location writes 50. The original game clears the equipped slots and returns the items to inventory on retrieval. The checks compare the equipped slots at F047, inventory at F32A, quantities at F36A and location byte against the expected intermediate and final values.

The 26 visits and 36 input tests cover 213,483 frames per side, with 118 English text captures. Four further Clover walks match their logs, images and memory snapshots over 43,997 frames. These extra visits remain separate from the eight-opening audit.

## [Carrying equipment through the rescue](../work/poppy-gear/final/index.html#rescue)

Two more walks from power-on add 70,510 frames per build. The left and right cabinets retain their flags through arrest. Event 412 runs the native restore command at 53D38F. On the next frame the inventory receives the items, on frame 12,369 for the left cabinet and 12,385 for the right. The hiding place clears two frames later in each case. The checks compare all 64 bag bytes, all 256 storage quantities and eight equipment slots.

The left walk agrees through Myules. On the right the same input reaches Tatyana at different times after frame 20,165. Poppy talks to the local in 4D4 first. Both finish on 05F at (328, 256) with matching party, flags and goods. The difference in town movement remains visible in the report. On both walks Clover and Poppy show Japanese names in Mikhail’s English speech. The B59 name call saves its return at D522 when nested inside 412. The existing English reader looks at D51D.

## Storage and replay

The new scripts use 53AD00–53AE2D and 53AE48–53B02C including separators. The 3,072 event lookups and 229,379 marker checks differ only at the five selected events and 126 new marks. The trial SHA-256 is `b9257e4d4526f2a62c8b59feae5cd9e9ba33c73046caaf26fcad077e1e16bddc`. It inherits both provisional Sorrel layouts.

Run `python3 -B -m tools.poppy_check` to check the local evidence and rebuild the gallery. Run `python3 -B -m unittest tests.test_poppy` for the suite including negative checks. To capture again with the retained Clover recordings, use a fresh folder.

```python
from tools import poppy_run as run
root = run.p.ROOT / "replay"
run.record(root)
run.boundaries(root)
run.earlier(root)
run.rescue(root)
```
