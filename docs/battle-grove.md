# Default battle actor headers

[Compare the battle panels](../work/battle-grove.html) · [Custom keyboard names](battle-names.md) · [Battle commands](battle-brook.md)

Grove draws the eight original leads in Bold at the top left of the battle command screen. The frame keeps the size measured from the Japanese name. The first five names appear in Julian’s opening battle. The last three use assisted tests of the same encounter.

| Name | Bold width including outline | Available width | First verified source |
| --- | ---: | ---: | --- |
| Khalid | 33 | 64 | FD:14A0 |
| Julian | 33 | 64 | 7E:F300 |
| Ellen | 26 | 48 | FD:1488 |
| Sarah | 31 | 32 | FD:1490 |
| Thomas | 41 | 64 | FD:1498 |
| Mikhail | 37 | 64 | Assisted player |
| Monika | 37 | 48 | Assisted player |
| Katarina | 46 | 64 | Assisted player |

## Name selection

The [draw hook](../asm/battle_grove.asm) at C2:37CB checks the source before calling the existing renderer. It keeps C2:37A5 and the keyboard width calculation intact. For party members it accepts aligned records at FD:1480–14BF. For the player field at 7E:F300 it checks all eight bytes against the original name for the actor ID at 7E:F000. The battle window origin, field count and measured width must also agree. A custom name or a different actor's Japanese name keeps its existing rendering.

The code restores the checkerboard and edge tile before the display transfer. A Japanese outline can extend into the left edge. Drawing only the replacement tiles in an early trial finished a tick early and changed later damage. The revised routine preserves the original completion ticks on both turns. Code, metadata and tiles occupy parts of D8:90C0–97FF and D9:ED40–EF3F.

### Punch timing

On the first combined build the second Khalid header after selecting Punch finished at scanline 223 of frame 10517. The renderer copied each two-byte word in a loop. This shifted the entire order of damage even though the selected command and final HP agreed. The isolated actor and command controls both retained the original damage. The target-only control reproduced the discrepancy.

The revised header uses two descending 65816 block moves, one for each half of the name. The second header now finishes on scanline 217 in that replay. The first observed HP changes return to frames 11440, 11710 and 11860, with Lobo at 42, 11 and 0 HP. The [new comparison](../tools/grove_preview.py) checks all ten action traces against Brook as well as the isolated comparisons. This catches changes that would be present in both halves of a command test. See the [original failure](../work/grove1/battle/trial/punch/rows.tsv) and [revised trace](../work/grove3/battle/trial/punch/rows.tsv).

### Katarina’s solo turn

The first block copy fixed Punch but a solo Katarina test exposed another timing problem. On the [Abyssal Naga route](../work/grove2/matrix/followA16/trace.tsv) the native draw returned on scanline 218 and the added copy ran into the next frame. Event B41 then began on frame 9432 instead of 9793. Restoring only the old actor renderer restored the original event timing.

For a verified default Katarina name, the hook now increments the staging pointer by one, draws the last three original glyphs, restores the pointer and copies all four cells of the English header. The measured frame width, name bytes and custom name path stay intact. The revised header returns on scanline 198 in the two [room](../work/grove/boss/short-A16/timing) [probes](../work/grove/boss/short-6E6/timing). The complete [A16](../work/grove3/matrix/followA16/trace.tsv) and [6E6](../work/grove3/matrix/follow6E6/trace.tsv) replays must still match the Japanese event times. These room fixtures set a continuation flag after combat to exercise the next dialogue.

### Victory routes

The [boss comparisons](../work/grove-preview.html#bosses) use the [assisted solo loadout](post-combat.md) in addition to the room fixtures. The two cartridges follow identical inputs with the same temporary gear, stats and skill. The game sets the victory flag. All 68 action and HP samples on the rooftop and 58 in the Gwayne encounter agree with Japanese Rev 1. The verifier checks the name against the Bold glyphs and the rest of the opaque battle panel against the Japanese capture.

| Boss | HP during combat | Dialogue pause | Close |
| --- | --- | ---: | ---: |
| Abyssal Naga | 16,999 → 11,754 → 6,125 → 194 → 0 | 12,727 | 12,778 |
| Gwayne | 16,000 → 13,619 → 6,579 → 822 → 0 | 11,541 | 11,682 |

## Verification

Two cold boots with blank save RAM follow the same inputs through Ellen's Tomahawk. Each image then loads its own checkpoint for six paired tests. Two branches use the eight-letter custom names WWWWWWWW and Iiiiiiii through two turns. Three short branches update the player ID, active combat copy and eight-byte name to check Mikhail, Monika and Katarina. The last assigns Mikhail’s Japanese name to Julian to check the mismatch path. These short branches stop after the second panel. They do not simulate the other protagonists’ opening battles.

The verifier checks 32 complete 1 KiB actor buffers, 78 command rows, 29 paired screens and 27 combat samples. It requires equal draw ticks, names, borders and WP where unchanged. Every translated name is checked for its exact Bold ink and outline. The lower half of Khalid’s command list can still be loading when the screen is sampled at 10503. Only the empty lower block or the recorded complete pattern is accepted there. Both alternatives retain full checks of the actor header and staged command rows. The gallery shows the header crop for that sample.

Run `python3 -B -m unittest discover -s tests -p test_battle_grove.py` for the layout, fallback and pixel tests. To collect a fresh pair use a new comparison directory.

```python
from pathlib import Path
from tools import battle_grove, brook_build

base = brook_build.build()[1]
trial = battle_grove.apply(base)
root = Path("work/grove-actors-replay")
battle_grove.replay(root, base, trial)
print(battle_grove.verify(root, base, trial))
battle_grove.gallery(root, Path("work/battle-grove.html"))
```
