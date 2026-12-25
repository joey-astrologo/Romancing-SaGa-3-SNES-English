# Chestnut battle spell checks

[42 spells and five actor or row checks](../work/chestnut-spells/final/index.html) · [Recorded comparisons](../work/chestnut-spells/final/results.json) · [Three action panels](battle-response.md) · [Verification code](../tools/chestnut_spells.py)

These checks compare Beech’s spell commands and spoken announcements with Chestnut. They also check all five earlier actor and command position examples. The separate [Defend turn](../work/chestnut-spells/low4/index.html) includes the enemy skill Wind Dart. That action uses a different reader from the spell with the same name.

## Two routes and their fixtures

The regular Squall command comes from Thomas in Julian’s opening. A second cold start chooses Julian’s None specialty and selects Sunshine. Both use controller input from power-on. The other recordings start from the same Beech forest checkpoint. The test verifies its SHA-256 before use.

| Main checks | Recordings | Casts seen | Setup |
| --- | ---: | ---: | --- |
| Squall | 1 | 1 | Controller only |
| AA, B1, C1 and C0 | 4 | 4 | Replace the current battle list entry |
| Assisted | 37 | 37 | Battle list entry, 99 MP, 999 HP for each enemy |
| List | 37 | 15 | Battle list entry with Thomas’s 6 MP |
| Dim | 37 | 0 | Battle list entry with 0 MP |
| **Total** | **116** | **57** | **42 distinct names** |

List and Dim check what the player sees when selecting a command. Some recordings finish before the character acts. A cast counts only when the announcement appears. The 37 zero-MP cases check disabled colors and unspent MP. The other spell records include the all-MP case and active or disabled commands according to the source costs.

| Extra recording | Actor | Command | Setup |
| --- | --- | --- | --- |
| none | Julian | Sunshine, row 1 | Controller only, from power-on |
| plain38 | Thomas | Squall, row 1 | Controller only, from checkpoint |
| sarah38 | Sarah | Squall, row 1 | Assisted MP and school |
| wind | Thomas | Squall below Wind Dart | Assisted school |
| life | Thomas | Water of Life below Squall | Assisted second entry |

The five additional cases each spend one MP. The test checks the timing of that deduction and the presence or absence of a victory before the end of the recording. Assisted selection proves how the game renders and handles the supplied entry. It does not establish when the party learns that spell.

## What has to match

Each cartridge SHA and capture manifest must agree with the chosen build. The checks compare saved game state, staging buffers, draw traces, recorded hardware layers and the full announcement images. The command tests measure opaque lettering, outline, costs and cursor independently of animated scenery. Each spoken name is checked against local Steam records and the complete Bold mask. The mark has three clear pixels before it. Fourteen titles that previously differed by ten pixels or more have equal margins or one extra pixel on the right. Sunshine retains 36 left and 31 right.

The recordings contain 128,510 main battle state samples and 11,750 additional position samples. They compare 1,663 paired files and 2,854 sampled hardware layers. A brightness write can move horizontally only inside vertical blank and must retain its frame, scanline, address, brightness and blank status. The verifier pins the entire reviewed sequence of those offsets for each image.

## Builds

* Beech control — `f495877ef39af5fad64ea5b72325c976c558a249ccaf9f7a74de0e1a2ab7f2a3`.
* Restored Chestnut — `435fca6b531eb061feb479d579572d11a62b5f45798411222ae9b59897ed6d2a`. All 121 comparisons match, including all 125,830 brightness writes.
* Rejected trial — `f0f64a8df08271f716f37561d506ed5eb5f16f565f3bebb82eaf8da81d7642b5`. The spell comparison passed but Khalid’s first battle diverged. This remains a negative fixture in the separate route check.
* Corrected action trial — `dd163f14b39aa0ef7a5f94f5eafe887dac4467b85f3e55e501c60ce3e23f62c5`.

The corrected trial passes all 121 comparisons. All 140,260 sampled battle states match. Across 19 recordings, 533 of the 125,830 brightness writes shifted horizontally within vertical blank by at most 24 master clocks. There were no changed frames, scanlines, brightness values or any other recorded file differences in the comparison set. The remaining 102 recordings had no brightness timing differences.

## Reproduce

Run `python3 -B -m unittest tests.test_chestnut_spells tests.test_battle_response_guard`. To regenerate the guarded trial in a fresh private folder with two Mesen workers, use the following commands from Python.

```python
from tools import battle_response as b, chestnut as c, chestnut_spells as s

root = s.ROOT / "repeat"
image = b.guarded(c.release_images()[0])
s.capture(root, image, candidate=b.GUARDED, workers=2)
summary = s.gallery(root)
```

Use `s.verify()` to check the existing guarded trial without launching an emulator. The original candidate remains available through `s.verify(s.ROOT, candidate=s.SHA)`. The separate Restored recordings use `s.verify(c.ROOT / "restored" / "spells", candidate=b.RESTORED)`.

## Dogwood follow-up

The same 121 spell and position recordings were checked against Beech for [timed Dogwood](../work/dogwood/timed/spells/index.html) and [Dogwood with the story gate](../work/dogwood/gate/spells/index.html). Both matched the recorded state and lettering, including the ordinary Squall and Sunshine routes. In the timed trial, 243 horizontal shifts affected 15 recordings and reached at most 16 master clocks. In the gate image, 240 shifts affected 15 recordings and reached at most 20 clocks. All remained within the same scanline during vertical blank. Recheck those folders with `s.verify(path, candidate=b.TIMED)` or `s.verify(path, candidate=b.GATE)` respectively.
