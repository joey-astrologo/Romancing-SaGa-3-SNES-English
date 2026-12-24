# The war council · Steam event 852

[Field screenshots](../work/camp-council/index.html) · [Replay data](../work/camp-council/43eb2ad7/results.json) · [Compiler and checks](../tools/camp_council.py) · [Tests](../tests/test_camp_council.py)

This independent 8 MiB experiment starts with the [Julian branch](camp-julian.md) at `59fd49e1…`. It changes the last five speeches in 852 that differed from Steam. The compiler reads English cells, resolves names against the same database and reflows the original words at spaces. It preserves all 13 Steam pauses in these five speeches. The 14 other messages and the original calls to 853 and 858 retain their script bytes. The output is `43eb2ad75e97d43b33c083d3c35c7d7633e98c5d762b189cc0d6e091b98f0738`.

| Steam line | Pauses | Name and layout observations |
|---|---:|---|
| 60876 | 3 | Monika begins the warning with a comma. |
| 60902 | 3 | Steam refers to the palace and leaves out the Loanne lookup. |
| 60972 | 3 | Steam adds Loanne. Count, Leonid, Loanne and Monika all resolve live. |
| 60989 | 1 | The reply retains Brother and fits the small window. |
| 61003 | 3 | Monika appears in the second sentence, with the complete warning about sunlight and blood. |

## Field evidence

Six controller-only Snes9x runs compare the parent and trial from cold boot. The trial reached 599 marked blocks and 21 live lookups on each route. All 39 new dialogue screenshots matched the expected visible ink. Word gaps around the new default names measured five pixels. The 17 retained stops on Mikhail’s route matched the parent’s white foreground pixels. For the Sinon reply, the verifier checks the lower window separately because the revised 60876 text remains visible above it.

| Route | Trial samples | Next event | Matching later state transitions | Additional frames | Final idle state begins |
|---|---:|---|---:|---:|---:|
| Mikhail | 4,980 | 858 | 1,016 | 268–270 | 10,382 |
| Julian | 22,570 | 853 | 278 | 270–271 | 27,867 |
| Khalid | 22,700 | 858 | 1,112 | 269–270 | 27,558 |

On Khalid’s route the map coordinates update one sample later on frame 23003, before the new dialogue. The on-screen [parent](../work/camp-council/43eb2ad7/full/controls/khalid/map.png) and [trial](../work/camp-council/43eb2ad7/full/captures/khalid/map.png) images at that frame are byte-identical. The event, map and cursor match throughout. Coordinates agree again at 23004. Other pre-852 samples match exactly. All three routes retain their ordered movement and script activity, with the next event starting 270 frames later under the same schedule of button presses.

Two additional assisted runs temporarily substitute a three-byte or eight-byte Japanese player name for Monika at the three new lookups. They restore Mikhail's slot on the following frame. The longer edit shares the original name's first three bytes. Both cases use the native glyphs and flow the following words to a new row. Six captured screens match both name pixels and surrounding text. A separate two-row suffix keeps the entire second paragraph of 61003 visible. These are tests of the name reader. No keyboard entry or player-controlled Monika route is implied.

## Layout and replay

The 3,482-byte script at 42:0000–0D99 saves 42:0D8B with limit 0D9A when calling 853. The [475-byte guard](../asm/camp_council.asm) at 45:3000 hooks the fallback at 45:024E. It reuses the existing byte checks for 14 older lookups. The seven new lookups use 1,472 mask bytes at 45:3800. Each path visits 599 of 636 marked positions, with 37 positions specific to each name variant. This image keeps the parent’s event 853.

Run `python3 -B -m unittest tests.test_camp_council` for the offline tests. The saved captures can be rechecked as follows. To repeat the eight emulator runs, use a fresh folder and call `c.capture(root, parent, image)` before verification.

```python
from tools import camp_council as c, camp_julian, camp_literal, juniper_checks, rowan_build

first = juniper_checks.english(rowan_build.build(), mp=True)[0]
parent = camp_julian.build(camp_literal.build(first))
image = c.build(parent)
root = c.r.WORK / "camp-council" / "43eb2ad7"
print(c.verify(root, parent, image))
page = c.gallery(root)
```
