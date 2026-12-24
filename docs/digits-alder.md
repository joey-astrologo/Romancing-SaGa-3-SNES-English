# F02 · HP in the equipment panel

[Compare the six live party members](../work/alder1/hp/index.html) · [Isolated trial on Spruce](../work/digits-alder/index.html) · [Birch spacing reference](../work/birch-number-spacing.html)

In the equipment menu, look between **HP** and **LP** on the right. Each digit keeps its original shape in a 10-pixel column. The hundreds, tens and units columns start at X 319, 329 and 339 on a 512-pixel screen. A one-digit value appears in the units column. The full three-digit field has room for two blank pixels between wide digits. This keeps the units close to their original position and centers the narrow 1 within its column. On [Khalid’s 170](../work/digits-alder/pairs/trial/13860.png), the entire 106-pixel ink mask matches the approved Birch fixed-spacing sample.

The left party list, LP, defenses, other statistics, business screens and keyboard retain their existing rendering. The game still supplies the value at actor offset `$16`. The renderer reads this value without changing the actor or the saved game.

## How the redraw works

[Spruce](digits-spruce.md) stores finished age masks for a known roster. HP changes during play. The [builder](../tools/digits_alder.py) extracts ten rows per numeral from the high-resolution sheet at ED:BA40 and adds one blank glyph. The [65816 routine](../asm/digits_alder.asm) chooses three glyphs using integer subtraction. It suppresses leading zeros and retains internal zeros. Values above 999 display 999 as a guard against reading outside the table.

* The party title has eight 16-pixel cells. All 28 titles fit in six. The second cell reserved for M, F or ? is always blank. The builder checks these bounds before applying the edits.
* On the first draw, the English overlay uses the final two title slots for HP, at WRAM 2CA8–2D27. Its map points both vacated title cells and the first old HP cell at the blank second sex cell. Only the two remaining HP cells point at tiles 218 and 21C. The 3,072-byte transfer size stays unchanged. The map queue grows from BC to D6 bytes.
* On subsequent switches, the direct redraw refreshes that 128-byte region inside its usual 640-byte transfer. It keeps the 15-byte HP packet in place for the next stat. The intercepted call checks the saved return address to distinguish the party menu from the confirmation profile. The profile keeps its original number routine.
* The shared call adds work before the confirmation wait. Four counts are removed from each actor's delay at E3:FC80. An early uncompensated experiment changed encounter timing and was discarded. In the retained trial, the largest pre-wait difference was 22 master clocks on frames 727–728. All tested scene-entry clocks and both emulators’ startup seeds match Spruce.

| Bus address | Purpose | New bytes |
| --- | --- | ---: |
| E3:F83E | Local entry points in existing direct-panel padding | 0 |
| EA:4BBB, E2:96BE, F9:AFB9 | Digit selection and rasterization | 205 |
| CC:E9BC | Eleven long pointers | 33 |
| EF:3C3F, FD:61C0 | Blank and numeral masks | 110 |
| FD:77C1 | Extra map entries after replacing the old terminator at FD:77C0 | 16 |

The [passive trace](../work/digits-alder/pairs/trial/hp.tsv) shows sequential reads of FD:77C0–77D0 in the initial map transfer only. In [Spruce](../work/digits-alder/pairs/control/hp.tsv), that reader stops at the old FF terminator. The other allocations leave the first FF in each gap intact. This evidence covers the measured route.

## Checks

The isolated trial on Spruce has SHA-256 `87bec3a494ea148ee82f9d9bd407dfcdd02843df1cec3f3a1b3aaa2044736b00`. The [Mesen observer](../tests/mesen/digits_alder.lua) follows Julian from reset past the first fight, through six Down presses in the panel and back to the main menu. The seven settled readings were 75, 85, 77, 75, 170, 65 and 75. The first and last show Julian. The trial kept all 1,024 party bytes and matched surrounding pixels outside the existing walking-sprite regions. Every switch had complete old HP graphics through input +2 and complete new graphics from +3. The six 17-frame sequences also check the title, stat labels and HP screenshots for incomplete redraws.

A second comparison keeps compact HP on both cartridges and restores the older redraw call on one. The older path uploads a full English overlay for each member. On the direct path the E3:F50F header sample precedes the HP draw, so all 640 sampled bytes must still match the original title and sex. The final VRAM masks must match on both sides.

The [temporary reset program](../asm/digits_alder_fixture.asm) calls the actual cartridge renderer for every integer from 0 to 1000. A [separate observer](../tests/mesen/digits_alder_fixture.lua) checks X, Y, the stack, direct-page preservation at 40 and both boundary words. The verifier decodes 128,128 bytes of output and compares every mask with independently packed expectations. This bench test includes the guard case. The controller route supplies ordinary gameplay values.

The eight openings, a declined confirmation and Sarah named WWWWWWWW were also replayed on the isolated build. Snes9x checks include Julian named ABC through frame 10600, the ride’s tavern frame and Khalid’s exit at frame 9559.

The [integrated comparison](../work/alder1/hp/results.json) repeated the paired menu and CPU checks on Alder `feeed773` against the same cartridge with just the compact HP edits removed. The [original](../work/alder1/hp/control/13860.png) and [compact](../work/alder1/hp/trial/13860.png) images show Khalid at frame 13860.

## Reproduction

Run `python3 -B -m unittest tests.test_digits_alder` for the six offline tests. Use an empty working directory under `work` for the additional emulator recordings.

```python
from tools import digits_alder as hp, regression as r, spruce_build

base = spruce_build.build()[1]
image = hp.apply(base)
root = r.WORK / "digits-alder-new"
hp.replay(root / "pairs", base, image)
print(hp.verify(root / "pairs", base, image))
hp.gallery(root / "pairs", root / "index.html")
print(hp.range_test(root / "range", image))
print(hp.timing(root / "timing", base, image))
```

The integrated runner can use `hp.control(parent, trial)` to remove only the HP edits and `hp.Switch` in place of the earlier panel checker. The two comparisons accept the same direct trial recording.
