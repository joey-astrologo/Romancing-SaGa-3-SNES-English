# Attacking bosses in Willow

Gwayne and Abyssal Naga now show their English names in the lower left on their turns. The [Gwayne replay](../work/willow5/boss/menus6E6/enemy-1.png) shows the blue panel. His [third turn](../work/willow5/boss/menus6E6/enemy-3.png) uses the original red palette. The [rooftop replay](../work/willow5/boss/menusA16/enemy-1.png) shows the wider Naga panel.

| Name | Source | Width including outline | Available | Draws | White pixels | Outline pixels |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Gwayne | FD:0EF8 | 41 | 80 | 3 | 211 | 191 |
| Abyssal Naga | FD:12B0 | 72 | 96 | 7 | 372 | 340 |

## Cartridge changes

The [builder](../tools/enemy_willow.py) redirects the attacker call at C2:C9E2 to a [211-byte routine](../asm/enemy_willow.asm) at FF:FB04–FBD6. It guards the native draw routine, the actor source records and both existing [Cedar target strips](../tools/target_cedar.py). The two labels reuse the English graphics already present at EA:4E60 and E1:FE20.

Only FD:0EF8 with six cells and FD:12B0 with seven cells match the new copies at origin 1504. Other actors and placements keep the native draw. The English rows start at x=24 and y=167. The two strips at 7E:AC20 and 7E:AE20 include the left border. A final blank tile fills the Naga panel's extra eight pixels. The original right borders stay intact.

## Khalid’s route

The first integrated version checked every actor twice. It passed the two boss fights but advanced Khalid’s forest route early at frame 21283. Disabling only the attacker hook restored his original trace. A shorter hook that still reloaded the source in the native routine also changed the route.

C2:C9DC–C9E1 already restores the bank in A and the source in X. The new entry compares X against the two boss offsets. For all other offsets, it reproduces FE:AADA–AAED without fetching the same source again, copies both coordinates in one 16-bit transfer and resumes at FE:AAEE. The [unit test](../tests/test_enemy_willow.py) pins the register setup, both branches and the reentry point. The builder guards the native coordinate routine as well. The [full controller route](../work/willow5/camp/khalid/trace.tsv) matches the dialogue-only build through the final destination. The ordinary [camp tests](camp-willow.md) compare the whole route with Maple, accounting for the moved text.

## Timing and coverage

The first trial copied both labels after rendering every native glyph. Four Naga draws then returned one frame late. The current routine advances the Naga source by one byte for the temporary Japanese row. It restores the source and horizontal pen, copies the two complete strips, and waits 1,897 iterations to compensate for the time saved. Mesen measured about 58,640 master clocks of extra headroom before this wait was added.

All ten entries at C2:C9E2 and returns at C2:C9E6 match Maple on the assisted Katarina routes. The complete event logs match, including all 126 action and HP updates. The Gwayne copy adds about 17,000 master clocks inside its original return frame. In the combined build the following Windup action enters C2:CC78 on frame 9465, one frame later than Maple, and still returns on frame 9465. This is a separate action hook. Settled screenshots alone cannot establish the first visible frame because Mesen's screenshot timing varies between recordings.

**The graphics reach VRAM on the same frames.** The [first and third turn probe](../tests/mesen/enemy-willow-vram.lua) compares 43 full VRAM snapshots. Both cartridges receive the actor row at byte offset 6A00 on frames 8721 and 9903. Only the expected name pixels differ. The [Windup probe](../tests/mesen/willow-windup.lua) covers another 55 frames. Both cartridges hold the Windup row from 9468 through 9502 and the Gwayne row from 9471 through 9505.

These checks cover three Gwayne turns and seven Naga turns. Other enemies, formations, action timings and physical consoles remain unverified. The [assisted setup](post-combat.md) supplies the temporary player stats and equipment. The [actor recorder](../tests/mesen/enemy-willow.lua) only reads the two calls, the 1 KiB staging region and the screen.

## Rechecking

Run `python3 -B -m unittest discover -s tests -p test_enemy_willow.py` with the local cartridge and WLA-DX. The tests decode the actual two-bit graphics, check the borders, reject altered code and data, and exercise the separate top-left action check.

To replay this change alone from Maple with Mesen, use a new directory.

```python
from pathlib import Path
from tools import enemy_willow, maple_build, post_combat, regression as r

root = Path("work/enemy-willow-recheck").resolve()
base = maple_build.build()
trial = base[0], enemy_willow.apply(base[1]), *base[2:]
for role, build in (("base", base), ("trial", trial)):
    folder = root / role
    folder.mkdir(parents=True)
    post_combat.capture(folder, build, ("menus",), wrapper=r.TEST/"enemy-willow.lua")
    for key in post_combat.SCENES:
        post_combat.verify_case(folder / ("menus" + key), key, "menus", build)
for key in post_combat.SCENES:
    print(enemy_willow.verify(root / "base", root / "trial", key))
```

The isolated trial has SHA-256 `c602dc5807867f3fda1ed26a936cd8350ab8ebb175afbe3db2e6fcbc8d4ffe90`. The verifier checks all 20 staging snapshots against the controls and reconstructed output. It checks every letter, outline, shaded background pixel and the image outside the name field on all ten screens. In the [combined replay](../tools/willow_preview.py), `actions=True` leaves the upper action field to the [action verifier](../tools/action_willow.py).

To repeat the additional first and third turn VRAM comparison with the combined cartridge, use the same imports and `base` above.

```python
from tools import willow_build

for role, build in (("maple", base), ("willow", willow_build.build(base))):
    folder = root / role
    folder.mkdir()
    post_combat.replay(folder, build, "6E6", "menus", wrapper=r.TEST/"enemy-willow-vram.lua")
enemy_willow.verify(root/"maple", root/"willow", "6E6", actions=True)
assert enemy_willow.verify_vram(root/"maple", root/"willow") == 43
```
