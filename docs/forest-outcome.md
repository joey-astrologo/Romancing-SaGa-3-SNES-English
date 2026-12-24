# Forest outcomes after closing Inventory

[Analyzer](../tools/forest_outcome.py) · [Tests](../tests/test_forest_outcome.py) · [Original route and timing study](item-forest.md)

The Pine party trial `b41a6a64` agrees with the pre-item control `9b420b13` on all eight first fights, field returns, equipment slots, bag contents and input schedules. Five recordings match every sampled state through the final frame. Three first diverge in the later movement of enemies after the menu closes. The 95-frame return snapshots agree across all 128 KiB of work RAM in every pair.

## Measurements

Numbers are Snes9x frames from power-on. A dash means the event was absent in the observation window. Each recording ends 2,570 frames after the control’s return to field event B44. The next load is the first sample with Julian’s equipment restored to the next battle record, 28 frames after the transition observed at 7E:D018. Enemy HP is sampled 50 frames after loading. It is a formation comparison, not an identification of every enemy species.

| Item | First B44, both | First movement difference | Control next load | Trial next load | Trial enemy HP |
| --- | ---: | ---: | ---: | ---: | --- |
| Balm | 14387 | 15529 | – | – | – |
| Quality Balm | 13696 | – | 15823 | 15823 | 74 |
| Supreme Balm | 13758 | – | 15571 | 15571 | 74, 88 |
| Panacea | 13517 | 14663 | – | 14990 | 74, 74, 88, 110 |
| Depetrifier | 13486 | – | 15375 | 15375 | 74, 88 |
| Faerie Stone | 12499 | – | 14186 | 14186 | 74, 74 |
| Celestial Dust | 13577 | – | 15848 | 15848 | 74, 88 |
| Everfrost Crystal | 13429 | 14575 | 15318 | 14902 | 74, 88 |

The final B press starts 1,080 frames after B44 and lasts four frames in each route. No more buttons are sent. The three movement changes first occur 62 or 66 frames after that press starts. In the [Panacea control](../work/item-forest/follow/control/3/later.png) the party remains in the forest. The [party trial](../work/pine-party/roster/forest/3/later.png) reaches a second fight. Everfrost Crystal reaches the same enemy HP group 416 frames earlier. The [earlier Japanese comparison](../work/item-forest/index.html#native) shows the sensitivity to a single frame of menu input. The Pine comparison uses identical inputs.

## Acceptance checks

- The analyzer checks the full candidate image against the pinned party build and any supplied translation edits. The recorded controller driver supplies 128,909 frame inputs over eight runs. A digest pins all button values and idle frames, along with separate checks on assisted loadouts. The historical captures contain no independent button log. The analyzer checks the original replay program and matching event checkpoints.
- The paired Snes9x records cover 54,517 sampled frames. Each sample includes 6,872 bytes covering the party, flags, bag, actor and command buffers, random cursor, event, coordinates and field block. Snapshots at five additional checkpoints must contain the corresponding bytes. Aggregate digests pin the complete original controls, screenshots and metadata.
- First-fight and return records through B44 +100 must match byte for byte. By default any shift fails. The optional historical Cypress comparison permits one specific Depetrifier prefix with a one-frame earlier return, guarded by a full prefix digest. It is disabled for Pine.
- A later difference must first affect the roaming entity region DA20–DF1F before the next transition. The event ID and player coordinates remain fixed across both runs. Party, equipment and inventory stay exact throughout. Only the four play-clock bytes can differ after the earlier new encounter begins pausing the clock. The random cursor, active combat and command records remain exact until the next combat load. A uniform nonzero timing offset on every comparable next load, when two or more are present, fails.
- All 104 screenshot pairs are checked. The compact HP and LP ink is derived independently from the original 16-pixel cells for each of six members in the party and bag views. Outside those fields the two menus match. When movement genuinely diverges, the later field images are listed separately in the report. The verifier preserves the original sample times throughout.

## Reuse

The analyzer reads existing recordings. It never builds an export or starts an emulator.

```python
from tools import forest_outcome, pine_party

root = pine_party.ROOT
image = (root / "test.sfc").read_bytes()
report = forest_outcome.verify(root, image, candidate=pine_party.SHA)
print(report)
```

Use `python3 -B -m unittest tests.test_forest_outcome` for seven tests, including rejection of deliberately changed first-battle damage, inventory, motion, time, random cursor, cartridge and input data.

For another private image, pass its digest via `candidate` and its independently approved text and rendering edits via `extra_edits` as physical offsets paired with their exact replacement bytes. Supply only trusted edits from the other feature builders. The analyzer recomputes both checksums. It refuses additional code changes in banks C0–C4. Setting `battle_items=True` overlays the exact Cypress item dispatcher and graphics, then checks command and action labels. Set `party_digits=False` for a comparison directly against the pre-item control without the Pine additions. The optional `screen_checks` mapping takes a screen name and a function of item index, original image and updated image that must affirm the requested language difference. Exact first-fight samples remain mandatory. No hardware or unrecorded play is covered.
