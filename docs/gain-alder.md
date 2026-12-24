# Party skill gains

Alder moves the eleven [solo skill labels](gain-linden.md) to the character who gained a level. The table below uses **assisted Whirlwind victories**. A separate [controller-only opening](gain-alder-natural.md) shows Ellen earning Axe/Club level 2 in Desert Lance. Each link shows the actual cartridge frame. The [alignment comparison](../work/gain-alder/alignment.html) shows the original and centered trials side by side. Both columns use unedited emulator captures.

| Skill message | Actor | Spruce | Alder |
| --- | --- | --- | --- |
| Sword/Greatsword Up! | Julian | [Original](../work/gain-alder/center/control/forest/12240.png) | [English](../work/gain-alder/center/trial/forest/12240.png) |
| Axe/Club Up! | Khalid | [Original](../work/gain-alder/center/control/khalid/12240.png) | [English](../work/gain-alder/center/trial/khalid/12240.png) |
| Spear/Shortsword Up! | Julian | [Original](../work/gain-alder/center/control/1/12240.png) | [English](../work/gain-alder/center/trial/1/12240.png) |
| Bow Up! | Thomas | [Original](../work/gain-alder/center/control/10/12285.png) | [English](../work/gain-alder/center/trial/10/12285.png) |
| Martial Skill Up! | Ellen | [Original](../work/gain-alder/center/control/2/12286.png) | [English](../work/gain-alder/center/trial/2/12286.png) |
| Soryu Arts Up! | Thomas | [Original](../work/gain-alder/center/control/1/12287.png) | [English](../work/gain-alder/center/trial/1/12287.png) |
| Shucho Arts Up! | Sarah | [Original](../work/gain-alder/center/control/3/12287.png) | [English](../work/gain-alder/center/trial/3/12287.png) |
| Byakko Arts Up! | Julian | [Original](../work/gain-alder/center/control/6/12240.png) | [English](../work/gain-alder/center/trial/6/12240.png) |
| Genbu Arts Up! | Thomas | [Original](../work/gain-alder/center/control/4/12287.png) | [English](../work/gain-alder/center/trial/4/12287.png) |
| Solar Arts Up! | Julian | [Original](../work/gain-alder/center/control/8/12240.png) | [English](../work/gain-alder/center/trial/8/12240.png) |
| Lunar Arts Up! | Thomas | [Original](../work/gain-alder/center/control/6/12287.png) | [English](../work/gain-alder/center/trial/6/12287.png) |

## What the game decides

The [Mesen fixture](../tests/mesen/gain_alder.lua) changes the formation to Whirlwind before Julian’s forest encounter. It records a checkpoint at frame 11864 after both enemies fall. Each of 13 paired setups restores that checkpoint, sets the tested skills to level 1 and marks their combat use. HP, WP and MP maximums are capped to avoid competing growth. The `forest` case keeps the ordinary opponent rating of 2. The other cases set 7E:2032 to 30, the rating observed in the Gwayne fixture. In the `khalid` case, Khalid has both Sword and Axe use. His first roll fails and Axe/Club increases. These changes exist only in test memory.

The SFC calculates candidate rates, rolls for each skill, picks the message and saves the earned level. The [verifier](../tools/gain_alder.py) compares input records, rates, rolls, frame numbers, the committed changes and all 1,130 captured field bytes. Case 2 exercises [three consecutive awards](../work/gain-alder/center/trial/2/trace.tsv) for Julian, Ellen and Thomas. Each captured random draw at C2:DD82 must agree with the rate and the committed level.

The 26 verified party windows cover all five characters and all eleven labels in this formation. Eleven more paired cases compare Katarina’s solo windows against Spruce pixel for pixel. The [solo recorder](../tests/mesen/gain_alder_solo.lua) also records the random draw, skill return and subsequent reward sequence. The checks cover the observed slots and winning sequences. They do not establish how often skills increase in ordinary play or every possible formation and label combination.

## Placement

The [renderer](../asm/gain_alder.asm) uses the leading skill’s row and column with the native D7:E5E3 tile table. It retains the Bold widths, glyphs and character spacing, replacing three existing code spans at C0:FF0D, EF:FF86 and FF:FA8F. It requires no new ROM space. The earlier solo Bow label starts one tile before the native lookup position, so that location has a specific adjustment. Controls and trials use the same frames and the same sequence of growth rolls.

Each party screenshot is taken seven frames after the second draw returns. Checks compare the staged text buffer, full video memory, sprite memory and every pixel against the expected English lettering and original surroundings. The first trial placed Ellen’s Martial Skill label 4.5 pixels left of center, with gaps of 11 and 20 pixels. Julian’s Sword/Greatsword label sat 4 pixels right of center with gaps of 15 and 7. Gaps run from the text’s advance width to the edge of the plain background, excluding the border.

The centered trial uses eleven spare bytes in the existing renderer for a column adjustment. The label table also accounts for window width. Both changes affect only the starting pixel. The letters and spacing remain identical. Ellen’s [first trial](../work/gain-alder/test/trial/2/12286.png) and [centered frame](../work/gain-alder/center/trial/2/12286.png) show the four-pixel move to the right, giving gaps of 15 and 16. Julian’s [first trial](../work/gain-alder/test/trial/10/12240.png) and [centered frame](../work/gain-alder/center/trial/10/12240.png) show the four-pixel move left, giving gaps of 11 and 11. Across all 26 windows the smaller gap is at least 11 pixels, and the gaps differ by at most one pixel.

The [integrated Alder comparison](../work/gain-alder/integrated.html) uses fresh Spruce checkpoints. It repeats the two original placement examples with the centered build at SHA-256 `feeed773ae7de6553f39729eea4918d5e27b98368147c8cf29d4fe2503157541`. All 13 party setups and all 11 solo controls passed in this build.

## Reproduction

Run `python3 -B -m unittest discover -s tests -p test_gain_alder.py` for source guards, storage, original solo anchors and test inputs. To rerun Mesen, use a fresh output directory.

```python
from tools import gain_alder, regression as r, spruce_build

parent = spruce_build.build()
image = gain_alder.apply(parent[1])
root = r.WORK / "gain-alder" / "recheck"
results = gain_alder.replay(root, parent, image)
# The comparison page uses the archived original trial as its left column.
if (r.WORK / "gain-alder/test/trial/10/12240.png").exists():
    gain_alder.alignment(root, results, root / "alignment.html")
print(gain_alder.verify(root, parent[1], image))
```
