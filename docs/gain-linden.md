# Solo skill increases

Linden translates all eleven weapon and magic level-up messages in Katarina’s solo victory window. The wording uses the Steam categories from system messages 328–338. The native window has one line, so the English labels end with “Up!” to keep both weapon names visible. The longest label uses 122 of 136 available pixels.

| ID | English on the SFC | Width | Aspen control |
| ---: | --- | ---: | --- |
| 0 | [Sword/Greatsword Up!](../work/linden1/gains/trial/0/gain.png) | 122 / 136 | [剣・大剣](../work/linden1/gains/control/0/gain.png) |
| 1 | [Axe/Club Up!](../work/linden1/gains/trial/1/gain.png) | 72 / 136 | [斧・棍棒](../work/linden1/gains/control/1/gain.png) |
| 2 | [Spear/Shortsword Up!](../work/linden1/gains/trial/2/gain.png) | 119 / 136 | [槍・小剣](../work/linden1/gains/control/2/gain.png) |
| 3 | [Bow Up!](../work/linden1/gains/trial/3/gain.png) | 44 / 96 | [弓](../work/linden1/gains/control/3/gain.png) |
| 4 | [Martial Skill Up!](../work/linden1/gains/trial/4/gain.png) | 85 / 104 | [体術](../work/linden1/gains/control/4/gain.png) |
| 5 | [Soryu Arts Up!](../work/linden1/gains/trial/5/gain.png) | 80 / 136 | [蒼龍の術](../work/linden1/gains/control/5/gain.png) |
| 6 | [Shucho Arts Up!](../work/linden1/gains/trial/6/gain.png) | 87 / 136 | [朱鳥の術](../work/linden1/gains/control/6/gain.png) |
| 7 | [Byakko Arts Up!](../work/linden1/gains/trial/7/gain.png) | 88 / 136 | [白虎の術](../work/linden1/gains/control/7/gain.png) |
| 8 | [Genbu Arts Up!](../work/linden1/gains/trial/8/gain.png) | 82 / 136 | [玄武の術](../work/linden1/gains/control/8/gain.png) |
| 9 | [Solar Arts Up!](../work/linden1/gains/trial/9/gain.png) | 77 / 136 | [太陽の術](../work/linden1/gains/control/9/gain.png) |
| 10 | [Lunar Arts Up!](../work/linden1/gains/trial/10/gain.png) | 80 / 120 | [月の術](../work/linden1/gains/control/10/gain.png) |

## What the replays establish

The [fixture](../tests/mesen/gain_linden.lua) restores the assisted Gwayne battle at frame 11000, before the game evaluates growth. It sets one skill to level 1, sets its battle use bit in 7E:22B4 and caps WP and MP at 250 so those increases do not compete. These are controlled setups. The game calculates the growth candidates, increments the skill to level 2, chooses the message and saves the new level to the character record. The fixture does not write the growth rate, message selector or result.

A twelfth case leaves MP uncapped and sets the Soryu use bit. The game increases maximum MP from 0 to 1. Both [Aspen](../work/linden1/gains/control/mp/gain.png) and [Linden](../work/linden1/gains/trial/mp/gain.png) display the existing “MP Increased!” lettering. This extends the evidence beyond [Birch’s temporary message substitution](reward-birch.md). It does not establish the frequency of these increases in ordinary play.

The [verifier](../tools/gain_linden.py) checks the source pointer, selector, width, position and draw frames. It compares every byte in the 4,096-byte staging capture and 65,536-byte video memory against the expected result, plus sprite memory and the final 1,130 bytes of character and inventory data against the control. Fixed screenshots at 11191 for Bow, 11192 for Martial Skill and 11193 for the other cases check every Bold pixel and the unchanged surroundings. The skill checks, message returns and subsequent Dragon Scale draw occur on the same frames in both versions.

## Cartridge limits

The [renderer](../asm/gain_linden.asm) replaces the second text draw at C2:CE3B. It checks the ending at FD:9A5E, selector, width and observed solo coordinates. Other windows take the native path. A short index table selects the starting position and text. The renderer reads the existing Bold width and bitmap tables, then merges each shifted scanline into adjacent tiles. This uses 571 new ROM bytes and eight temporary stack bytes. The first FF bytes at FD:ED90 and FA:5F92 remain unchanged, as do the earlier [battle table boundaries](reward-aspen.md). Party formations and other window positions remain unverified.

Run `python3 -B -m unittest discover -s tests -p test_gain_linden.py` to check composition, source guards, masks, all eight pixel offsets and detection of incorrect growth data. A fresh paired run can use a new directory.

```python
from tools import aspen_build, gain_linden, regression as r

parent = aspen_build.build()
image = gain_linden.apply(parent[1])
root = r.WORK / "linden-gain-recheck"
print(gain_linden.replay(root, parent, image))
print(gain_linden.verify(root, parent[1], image))
```
