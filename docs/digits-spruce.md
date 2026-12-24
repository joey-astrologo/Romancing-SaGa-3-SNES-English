# C01 · Character ages

[Compare the two live rosters](../work/spruce-digits.html) · [Birch spacing reference](../work/birch-number-spacing.html)

Spruce uses the original high-resolution numerals in **10-pixel columns** on both character-selection pages. The two columns start at screen X 202 and 212 in a 512-pixel capture. The year suffix stays at its original position. The gap between Julian’s 20 and the first pixel of **yr** is seven pixels. A narrow 1 stays centered in its column, visible in Sarah’s 16 and Monika’s 19. Select **Show digit cells** in the comparison to see the grid.

The [original](../work/spruce3/ages/control/Julian/selection.png) and [compact](../work/spruce3/ages/trial/Julian/selection.png) renderings of 20 both have 92 black pixels. Centering the captures on the same 120 × 36 grid as Birch yields exactly the two reference masks. The [second roster](../work/spruce3/ages/trial/Monika/selection.png) also checks the spacing of 1. The other menus, the later age display on the setup pages and all ages stored by the game stay unchanged.

## Rendering

The [original trace](../work/digits-spruce/baseline/age.tsv) showed that C5:9C77 calls the standard number routine and C5:9C8B queues the suffix. Five of eight 16-pixel cells in each name row are visible before the age. The last three slots are blank. The [routine](../asm/digits_spruce.asm) uses two of those spare slots. It updates the four tile references in the queued age field, then clears and fills the spare slots before the normal upload. The title row, year suffix and first five cells remain intact. Each row transfer still carries 1,024 bytes.

The [builder](../tools/digits_spruce.py) reads the digit shapes at ED:BA40 and checks the original eight age and character records at FE:961B. The seven distinct ages need 30 bytes each. Two characters share the mask for 20. This works for a fixed roster. Variable quantities such as HP or prices will need a runtime renderer and their own alignment and upload checks.

| Address | Bytes | Role |
| --- | ---: | --- |
| FF:FA22–FA3C | 27 | Jump and eight pointers within the existing [Vale renderer](creation-vale.md) |
| FF:FB00–FB03 | 4 | Existing wait counts, now 85 and 80 |
| FF:F0AA–F0FF | 86 | Update the map and clear staging space |
| C6:99AC–99FF | 84 | Expand three tile columns |
| FD:DFA1–DFFA | 90 | 20, 22, 27 |
| E2:5FB2–5FED | 60 | 33, 16 |
| FD:97B2–97ED | 60 | 19, 24 |

The trial takes 380 additional ROM bytes. It preserves the observed startup read at FD:DFA0 and leaves the first FF byte intact before each of the other two graphics runs. The shared keyboard masks at FF:FC00 and the standard number routine at C5:CBA8 retain their original contents.

## Evidence and reproduction

The [Mesen driver](../tests/mesen/digits_spruce.lua) adds queue and VRAM observations to the Brook controller schedules. The [standalone trial](../work/digits-spruce/pairs/results.json) on Linden covered 31 paired screens, 124 age fields, 68 row transfers, another ten samples after declining the profile and eight Snes9x startup seeds. The verifier compares each digit with the corresponding ink on the control. It checks every pixel outside the changed ink and permits only known walking poses for three portraits. The complete VRAM checks cover the original digit sheet, all four name and title uploads, and the left page tilemap at each settled screen.

The first prototype finished the roster copy early and changed Julian’s Snes9x seed. Adding 73 loop iterations on both pages restored all eight seeds. Queue samples differed by at most 84 master clocks. The intro event clocks agreed. The standalone run also matched the ride’s tavern frame and Khalid’s exit at tick 9559, and reached Julian’s keyboard-entered ABC encounter through tick 10600. The [shared creation checks](../work/digits-spruce/shared/results.json) passed 20 setup pages, 21 choice transitions and 15 edit samples with compact ages on both sides. Other input schedules and physical hardware remain untested.

The [integrated Spruce comparison](../work/spruce3/ages/results.json) repeated all 31 paired roster screens, 68 transfers, ten extra walk samples and eight startup seed checks. The same 84-clock maximum held. The two pairs in the gallery differ only in the age digits.

Run `python3 -B -m unittest discover -s tests -p test_digits_spruce.py` for five offline tests. They pin the Birch reference, exercise layout for all two-digit ages, decode every actor’s compact source data and reject changes to the original reader or occupied destinations.

To reproduce the integrated comparison, provide a fresh folder with the local Mesen and Snes9x installations. Omit the replay call to check existing captures. The separate creation suite still uses its ordinary controls with the digit changes on both sides.

```python
from tools import digits_spruce as ages, linden_build, regression as r, spruce_build

parent = linden_build.build()
trial = spruce_build.build(parent)
base = ages.control(parent, trial)
folder = r.WORK / "spruce-ages-replay"
ages.replay(folder, base, trial[1])
print(ages.verify(folder, base, trial[1]))
ages.gallery(folder, folder.with_suffix(".html"))
```
