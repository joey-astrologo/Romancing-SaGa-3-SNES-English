# Khalid's spear, unarmed command and sword techniques

[Review the paired battle screens](../work/battle-brook.html) · [Earlier announcements](technique-help.md)

In Julian's opening battle, press Right on Khalid's Khamsin command to see Long Spear. Press Down once to select Sweep. Left from Khamsin opens Punch. Both paths use the normal starting loadout. The separate actor header can still show Japanese.

The other four branches put one alternate sword technique in the active combat copy of Artful Slash at 7E:22B8. The test changes that byte after loading the opening checkpoint. The cartridge does not grant the techniques. The original game handles selection, targeting, WP, animations and damage on every route.

| Selection | Setup | WP spent | Bubble draw ticks | Wolf and fairy HP at tick 12000 |
| --- | --- | ---: | --- | --- |
| Sweep | Controller | 0 | 11383–11384 | 0 and 47 |
| Punch | Controller | 0 | No announcement | 0 and 88 |
| Cross Slash | Skill 19 | 4 | 11369 | 0 and 0 |
| Riptide | Skill 20 | 4 | 11341 | 0 and 88 |
| Backstab | Skill 21 | 7 | 11434–11435 | 0 and 88 |
| Monsoon Slash | Skill 26 | 10 | 11021–11022 | 0 and 18 |

These HP samples include the other actors' actions. They do not measure individual attacks' power.

## Drawing

The [assembly](../asm/battle_brook.asm) chains the earlier C2:3813 and C2:CC1A handlers. It checks the source bank, record, origin and measured width before copying the new label. Coverage is limited to those tested positions. Earlier and unrelated labels continue through their existing handlers. The command fields leave the final eight-pixel tile unchanged in the six- and seven-cell panels to preserve the right border.

Cross Slash initially returned a frame late. The revised code advances past the first two-byte glyph during temporary drawing, then restores the pointer before the final English copy. The native width calculation, outer frame and exclamation mark remain intact. New code and tiles occupy D9:E394–E688, D9:E700–ED3F and EA:04C0–0EDF.

## Verification

The integrated Brook comparison captured one cold boot per cartridge and restored each cartridge's own checkpoint at tick 10400 for six input branches. The verifier checks ROM identities, the opening trace, command positions, staging data, all five speech calls and 876 paired samples of actor, action, target, WP and enemy HP. It compares the 128-byte combat record at the beginning and end of each branch. All 27 command row transfers and five announcement buffers are checked including neighboring bytes.

The command screens check exact Bold ink and outlines plus opaque borders, labels and WP. Scenery can animate under the translucent panel. The five speech screenshots match pixel for pixel outside the translated names, including punctuation. Outcome screenshots are diagnostic. Combat state is the reference for damage because animation poses can shift at a fixed tick.

Run `python3 -B -m unittest discover -s tests -p test_battle_brook.py` for the layout, pixel and route checks. For a new paired replay use an empty folder.

```python
from pathlib import Path
from tools import battle_brook, vale_build

control = vale_build.build()[1]
trial = battle_brook.apply(control)
root = Path("work/battle-brook-replay")
battle_brook.replay(root, control, trial)
print(battle_brook.verify(root, control, trial))
battle_brook.gallery(root, Path("work/battle-brook.html"))
```

## Earlier command and speech handlers

Brook uses the same two hook sites as previous releases. The combined check branches from each cartridge’s checkpoint before Khalid’s first command for Parry, Artful Slash and Demilune, then uses a separate cold boot for Ellen’s Tomahawk. It compares 438 additional Khalid samples, nine Tomahawk samples, the command lettering and costs, and the three prior English speech buffers. Animated scenery and walking poses can differ in these runs. Command comparisons cover opaque menu colors. The Artful Slash and Demilune speech frames match in full. See [the previous handlers](technique-help.md) and [Tomahawk](tomahawk.md).
