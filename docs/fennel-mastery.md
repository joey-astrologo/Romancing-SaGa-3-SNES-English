# Three skill mastery notices

[Combined pictures](../work/fennel/fixed/mastery/index.html) · [Combined proof](../work/fennel/fixed/mastery/results.json) · [Standalone pictures](../work/fennel-mastery/cold/index.html) · [Tests](../tests/test_fennel_mastery.py)

Steam system line 342 reads “You acquire {ACTION}!” The original Japanese line contains the skill name followed by の and then 極意を取得した. The [Fennel overlay](../tools/fennel_mastery.py) uses “You acquire” on the first line and the skill name and exclamation mark on the second. Both lines keep the same left margin and Bold lettering as [other victory notices](battle-maple.md). They use the usual one clear pixel before the exclamation mark for rewards. The separate three-pixel spacing in speech bubbles stays unchanged.

| Controller route | Japanese skill | Steam title | Skill ID | SFC source | Visible frames |
| --- | --- | --- | ---: | --- | --- |
| Thomas | 影ぬい | Shadow Weave | 130 | FD:2CD4 | 25,552–25,593 |
| Khalid | アクセルスナイパー | Lightspeed | 94 | FD:2B6C | 71,703–71,727 |
| Khalid | みね打ち | Blunt Strike | 40 | FD:2950 | 71,737–71,796 |

## What changes

The [reader](../asm/fennel_mastery.asm) intercepts only the final draw at C2:D146. It checks the FD:9ADD source, drawing mode, count, text selector 1D, origin 0604, skill ID and native panel width. Any actor can get one of these three notices. The game still chooses which skill was learned. The other skills and the separate ward message use the existing renderer. The new checks add instructions on fallback, so the timing evidence applies to the three observed notices.

The code and tiles occupy parts of the previous mirror at 5E:EE00–F8FF. The builder verifies the Japanese source bytes, original mirror, caller, text table and Steam mappings. It checks direct references and leaves 5E:F5D0–F61F untouched around a preexisting reference pattern. The three result strips share the same “You acquire” graphic.

The code lets the original reader draw the last five characters of the Japanese line at their usual coordinates. This keeps its glyph cache and rendering scratch consistent. The two skipped characters provide time for the English tiles. The original reader returns to a short transfer routine, which restores the expected coordinates, register values and count, then resumes at C2:D14A. The window sizes, opening and closing animations and game logic are unchanged.

## Evidence and limits

Snes9x ran both routes from power-on, with controller input only. The standalone build is `cdbadf9fbb51eaef07bee6eb1aa474827d9e7c7affccf417deb272c2c3ee2d0f` on [Dill](dill-actions.md). The combined test compares `c6d7e876` with `e7474956`, isolating mastery after the Fennel command rows.

- All 162,266 field records agree on gameplay fields and controls. The Thomas route retains 13 victories after frame 36,999 and ends with 2,620 aurums. All 197,897 battle samples agree on RNG, actor, panel size and status. Four samples interrupt a different part of the title draw.
- The two captures around each of the three changes match on processor, video register and sound state. The verifier separately matches their work RAM hashes to the route and their VRAM changes to the transferred tiles. An earlier experiment passed the immediate CPU check but changed the later audio handshake. The final delays restore the sound state too.
- Of the 748 detailed pictures, 127 differ. Each difference stays inside the corresponding notification. The comparison checks the expected letters and outlines against the matching Japanese palette through the fade. The bottom eight pixels of the second line appear a frame later on both cartridges. All six chosen pictures in the gallery are extracted from the verified recordings.
- The full work RAM traces differ in drawing scratch, stack and title graphics. Each pair has a pinned list of changed bytes and values. The later check records the surviving title and stack regions and a hash of all other bytes each frame. It only accepts unchanged remnants or bytes overwritten identically. Thomas has 430 differing bytes at frame 26,100. They disappear by 38,944. Khalid retains 418 tile bytes and six stack bytes through the end of this recording. At the address checkpoint, only those 424 bytes differ.
- In the combined recordings the prior menu edits change where the CPU is interrupted. Differences from the standalone mastery comparison involve only scratch at 09FA–09FB and stack at 1F44–1F63. The video callback and the end of the CPU step observe the same four in-progress writes on both combined recordings. The standalone pair also observes a single write at 8D0D on frame 71,732. Separate checks pin both results.
- The campaign verifier binds both sides to their 63 corresponding Loanne files. Only `address.bin`, `boss.tsv`, `boss.z` and `field.tsv` differ between sides. It also ties every Thomas input and memory hash to the separately recorded route. No other mastery, ward, emulator or hardware timing is established.

## Recheck locally

Run `PYTHONPATH=. python3 -B -m unittest discover -s tests -p test_fennel_mastery.py`. The private checks require the original cartridge, Steam archive database and local captures. For an empty output directory use `m.replay(root, before, after)` before verification. The gallery and JSON are written with `write=True`.

```python
from tools import fennel as f, fennel_mastery as m

root = f.FINAL / "mastery"
before, after = f.read("no_mastery"), f.read()
proof = m.verify(root, before, after, write=True)
m.campaign(f.FINAL, root, before, after, proof=proof)
```
