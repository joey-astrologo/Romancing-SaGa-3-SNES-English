# WP and victory rewards

Willow translates the three post-battle messages seen in the [assisted Katarina fights](post-combat.md). The game chooses the outcomes, the item and the amount. These changes affect the display only.

| Message | Source | English capture | Frame |
| --- | --- | --- | ---: |
| 技の力がアップ！ | System 326 | [WP Increased!](../work/willow5/boss/menus6E6/gain.png) | 11192 |
| 竜鱗を / 手に入れた | System 339, item 220 | [You receive / Dragon Scale!](../work/willow5/boss/menus6E6/reward.png) | 11212 |
| 技の力がアップ！ | System 326 | [WP Increased!](../work/willow5/boss/menusA16/gain.png) | 12419 |
| 76オーラムを手に入れた | System 340 | [76 aurums gained.](../work/willow5/boss/menusA16/reward.png) | 12453 |

The Steam gain message uses SP. The SFC battle panel uses WP for the same cost pool, so this version keeps WP. The English currency message puts the amount first to preserve the original number renderer. Its plural wording also applies if the game ever awards exactly one aurum. That value was not observed.

## Boundaries of the change

The [assembly](../asm/reward_willow.asm) uses three separate calls to FE:AADA. Other messages still use the existing renderer.

* C2:CDDE checks the nine-cell window, the shared ending at FD:9A5E, the solo position and the zero WP selector. The selector separates the tested WP increase from MP increases. The complete 120-pixel field uses two replacement strips.
* C2:CEE6 recognizes the ordinary reward panel with item DC, the Dragon Scale. Its two rows show all 268 and 357 white pixels of the respective strings. Other items and inventory-full messages remain open.
* C2:CF4B recognizes the normal payment sentence at FD:9AA4 and one through five digits. FE:ABFA has already drawn the amount. The suffix renderer saves the last digit’s tile in both halves of the row, renders nine temporary Japanese glyphs, restores the digit tile and covers the suffix with the approved Bold lettering. A final checkerboard fill clears the unused space. The native text count and mode are restored before returning. Keeping all ten temporary glyphs pushed the four-digit case one frame late.

The [ordinary boss fixture](../tests/mesen/reward_willow.lua) is read-only. It records the call and return frames and all staging bytes before and after each draw. The WP bubble can be visible for only three frames on Gwayne. The fixture requests screenshots on the preceding frames to refresh Mesen’s displayed image. The [verifier](../tools/reward_willow.py) checks the complete output buffers, exact glyphs, outline pixels, unchanged numbers and the surrounding scene. Both standalone battle event logs match Maple byte for byte.

## Currency width checks

The [formatter fixture](../tests/mesen/reward_amounts.lua) restores a checkpoint from frame 12404, before any of these messages. At C2:CF11 it changes only the digit count at 7E:091A and the decimal digits at 7E:09D7 for this draw. It does not grant the displayed test amount. The ordinary unscripted amount for this assisted battle is 76. The control and translation use the same temporary inputs.

| Digits | Display test | Start | Return | English suffix starts at x |
| ---: | --- | ---: | ---: | ---: |
| 1 | [8](../work/willow5/amounts/trial/8/reward.png) | 12438 | 12440 | 48 |
| 2 | [76](../work/willow5/amounts/trial/76/reward.png) | 12439 | 12441 | 56 |
| 3 | [888](../work/willow5/amounts/trial/888/reward.png) | 12439 | 12441 | 72 |
| 4 | [8888](../work/willow5/amounts/trial/8888/reward.png) | 12439 | 12441 | 88 |
| 5 | [58888](../work/willow5/amounts/trial/58888/reward.png) | 12440 | 12442 | 104 |

Each width preserved its original start and return frames. The Japanese suffix can share the last tile of the number. The checker requires that tile to match the untouched number before the suffix draw and checks every other byte through the right border.

## Reproduction

Run `python3 -B -m unittest discover -s tests -p test_reward_willow.py` for source guards, graphic decoding, digit boundaries and neighboring bytes. For fresh Mesen replays, start in a new output directory.

```python
from pathlib import Path
from tools import maple_build, post_combat, reward_willow, regression as r

base = maple_build.build()
image = reward_willow.apply(base[1])
trial = base[0], image, *base[2:]
root = Path("work/willow-reward-recheck").resolve()
for side, build in (("control", base), ("trial", trial)):
    folder = root / side
    folder.mkdir(parents=True)
    post_combat.capture(folder, build, ("menus",), wrapper=r.TEST/"willow-boss.lua")
    for key in post_combat.SCENES:
        post_combat.verify_case(folder/("menus"+key), key, "menus", build)
for key in post_combat.SCENES:
    print(reward_willow.verify(root/"control", root/"trial", key))
print(reward_willow.amounts(root/"amounts", base, image))
```
