# Kick in the opening forest

[Paired controller captures](../work/hemlock-kick/index.html) · [Measurements](../work/hemlock-kick/results.json) · [Reader](../asm/hemlock_kick.asm) · [Verifier](../tools/hemlock_kick.py) · [Regression tests](../tests/test_hemlock_kick.py)

**Staged Hemlock still shows キック.** The private trial changes just the upper action title to **Kick**. The lower enemy name stays Japanese. The Steam archive matches SFC FD:35B2, enemy skill 101, in both the original bytes and the decoded Japanese. This action title has no exclamation mark.

Monika’s route with eight Ws selects Kick at frame 20,396. The side-by-side captures show frame 20,418. The original panel has 50 interior columns from 30 to 79. The Bold strokes are 22 pixels across with 14 clear columns on each side. The verifier compares all 127 white and 125 outline pixels with the font and checks that differences stay inside the Japanese title.

## Six ordinary routes

Snes9x boots each cartridge from power-on. The same controller inputs enter each name, walk into the forest and continue through camp. No RAM substitutions select enemies or moves.

| Character | Name | Kick selection frames | Field samples |
| --- | --- | --- | ---: |
| Sarah | Luna | 12,713 · 15,071 · 17,591 · 18,791 · 23,021 | 35,870 |
| Sarah | WWWWWWWW | 24,611 | 35,930 |
| Monika | Luna | 17,156 · 22,136 | 35,810 |
| Monika | WWWWWWWW | 20,396 · 25,376 | 35,900 |
| Ellen | Luna | 13,013 · 20,693 · 23,663 · 25,103 | 35,510 |
| Ellen | WWWWWWWW | 14,561 · 24,053 | 35,570 |

All 214,590 field samples agree on inputs, location, event, party, bag, story flags and RNG through frame 36,999. A second log compares 174,000 overlapping observations from frames 8,000–36,999 on these routes. These include the battle records, actor, source, status, a stack probe and the full D000–DFFF field block. The 16 selections all have actor 1597, origin 0105 and width 3. The gallery uses one representative natural screenshot. The other selections are trace evidence.

Eight additional Julian replays use assisted equipment. The trial matches all 54,517 battle and field samples, 40 full 128 KiB work RAM snapshots and the scheduled screenshots. These check earlier readers including [Sylvan Dart](dogwood-sylvan.md).

## Reader and timing

The guarded overlay adjusts 5E:6C85 and 5E:6C90–6C9C in the Sylvan reader. It uses the bank already in A from C2:CC72. Feint keeps its original route. Only sources above 358A in this dispatch range take the three-byte jump at 5E:6D10. A 110-byte reader starts at 5E:6EA0 and two 112-byte strips occupy 5E:6F20–6FFF. The tool verifies the existing action code, original data, mirror and local Steam source before building. It changes no attack tables, encounter logic or randomization code.

Only FD:35B2, actor 1597, origin 0105 and width 3 draw Kick. The reader skips one native glyph, restores the source and cursor, then transfers the two rows. The wait balances the shortened native render. Tests follow the assembled branches through every source in 34CC–3615 and every actor value for Kick and Sylvan Dart. They also check rejected banks, origins and widths and the stack on each return. **Unseen commands above 358A through 3615 can take extra clocks on their way back to the native reader.** The six routes show no other active source in this portion of the range.

The [assisted Mesen probe](../tests/mesen/hemlock_kick.lua) temporarily substitutes the panel source and actor on three Defend turns. It restores them before the original action resumes, so the assisted Kick screenshot appears at the right. The natural Snes9x screenshot is the placement reference. Sylvan Dart, Feint and Kick agree at all nine entry, return and continuation samples including registers, status, stack, scanline and master clock. The 2,800 state samples match. Only the expected two strips change in the command buffer.

Two ancillary Mesen screenshots can show different phases of the moving canopy light. The same image also varies across repeated recordings. The verifier accepts differences only for previously observed full-image hashes. At frame 13,200 it also compares all VRAM, OAM, palette bytes and the master clock directly. The Kick screenshots themselves must agree pixel for pixel outside the title.

## Three separate leads

All three remain Japanese in this trial. The values below come from Monika’s eight-W controller recording. The English widths and left/right margins are projections from the existing Bold font and the measured interior borders. Each spare pixel goes on the right.

| Japanese | Steam name and record | Address | Actor · origin · cells | Capture | Width · gaps |
| --- | --- | --- | --- | ---: | --- |
| クチバシ | Peck · enemy_skills 40 | FD:3350 | 1597 · 0105 · 4 | 16,806 | 25 · 20/21 |
| クロスボウボルト | Crossbolt · formation_skills 21 | FD:3C92 | 1588 · 0105 · 8 | 24,672 | 50 · 36/36 |
| ガルダウイング | Caldawing · enemies 223 | FD:1178 | 1597 · 1504 · 8 | 20,418 | 51 · 31/32 |

Peck and Crossbolt are upper action titles. Caldawing is a lower enemy label and requires its own actor check. The verifier confirms the original record bytes, both Japanese strings and the English spelling for each lead.

## Reproduce locally

The private control is Hemlock `cd009fe88f64276d37d97d235f51a859445b334560d8ee9756d6b065c29e6b45`. The isolated trial is `d42a20992dd9eec4ae4b3de6d8a10689618d743b6db2fd2e0f108fddc35bea1c`. The code requires the local archive database and the project emulator fixtures.

```python
from tools import hemlock_kick as k

trial = k.apply(k.CART.read_bytes())
summary = k.verify()
page = k.gallery()
```

Use `k.capture(fresh_root, workers=2)` for new recordings, then pass that directory to both checks. Standalone runs reuse the matching Hemlock item controls. Joined runs record both sides of every case and verify that the only difference between their images is the guarded Kick overlay and the checksum.

The [joined Redwood comparison](../work/redwood/trial/kick/index.html) pairs the no-Kick image `3d015c7e` with `dfb1523e`. The [measurements](../work/redwood/trial/kick/results.json) reproduce the same six ordinary routes, 16 selections, 14/14 margins, eight item checks and Mesen timing. Only the cartridge hashes differ between the two JSON reports. The two ancillary framebuffer images show different known forest phases in this pair. The natural Kick shot and assisted Kick shot both match outside their title, and the terminal native display data and clock agree exactly.

```python
from pathlib import Path
from tools import hemlock_kick as k

p = Path("work/redwood/trial")
control = (p / "no-kick.sfc").read_bytes()
image = (p / "test.sfc").read_bytes()
folder = p / "kick"
if not folder.exists():
    k.capture(folder, control, image, workers=2)
summary = k.verify(folder, control, image)
page = k.gallery(folder, control, image)
```

Run `python3 -B -m unittest tests.test_hemlock_kick` for the focused checks.
