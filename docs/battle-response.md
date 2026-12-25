# Three action panels after Defend

[Before and after](../work/battle-response/proof/index.html) · [Checks and timings](../work/battle-response/proof/results.json) · [Defend and Flee](battle-shortcuts.md) · [Builder](../tools/battle_response.py) · [Assembly](../asm/battle_response.asm)

Thomas defends with L, then A. This changes the naturally selected turns in Julian's forest fight. Lobo uses Conserve Strength, Faye uses Wind Dart and Sarah uses Rapid Volley. The paired Mesen recordings use the same opening checkpoint. The test supplies no commands, damage, party or enemy data through RAM.

| Source | SFC and Steam Japanese | Steam category and slot | English | Interior before → after | Margins | Active frames |
| --- | --- | --- | --- | --- | --- | --- |
| FD:3792 | パワーセーブ | enemy_skills 149 | Conserve Strength | 88 → 104 | 3 / 5 | 10688–10722 |
| FD:3864 | ウインドダート | enemy_skills 170 | Wind Dart | 104 → 104 | 27 / 28 | 10855–10889 |
| FD:2CDE | でたらめ矢 | skills 131 | Rapid Volley | 80 → 80 | 9 / 9 | 11328–11362 |

The original 6-cell window occupies 96 pixels before tile alignment. Its right border leaves 88 aligned pixels. Conserve Strength needs 100 pixels including the outline. Two more eight-pixel tiles give it 104 pixels and restore the corner. Its ordinary alignment already gives a margin difference below ten pixels. Wind Dart and Rapid Volley both exceeded the threshold and move toward the middle, leaving any extra pixel on the right. Counts include the two clear columns between the left border and the aligned tile area. They measure to the letter strokes. No punctuation is added to an action panel. The separate spoken version of Wind Dart still has three clear columns before the exclamation mark.

## Chestnut timing correction

[Corrected panels and all 49 shortcut draws](../work/chestnut-spells/low4/index.html) · [Timing report](../work/chestnut-spells/low4/results.json) · [Dispatch assembly](../asm/battle_response_guard.asm) · [Spell comparisons](chestnut-spells.md)

The isolated overlay below passed Julian’s opening but changed Khalid’s route after integration. With the first combined image `f0f64a8d`, an unrelated FD:3350 panel took extra time. At frame 14863 the random cursor was 61 instead of 62. The first proposed fix restored that path but still changed the FD:3738 action in Loanne. The next version left differences in temporary memory after FD:2B62. These results are why the later build uses `guarded`.

The corrected route starts from `435fca6b531eb061feb479d579572d11a62b5f45798411222ae9b59897ed6d2a`. Its SHA-256 is `dd163f14b39aa0ef7a5f94f5eafe887dac4467b85f3e55e501c60ce3e23f62c5`. It changes which source ranges reach the extra comparisons. For the observed misses FD:3350, FD:3738 and FD:2B62, the CPU executes the original number of dispatch cycles. The three translated labels retain their art and geometry.

* The dispatch starts at FA:5E20. The small-source branch uses the ten FF bytes at FA:5E16–1F. The preceding reader ends with a jump at FA:5E13 and the builder checks the full FA:5B10–5E7F span. The original cartridge has FF throughout FA:5E16–7F. There are no direct three-byte FA references to these ten bytes in the parent. The two extra readers at 5E:62C0 and 5E:62D0 fit inside the original action reservation.
* A test steps the assembled branches for every 16-bit X. Every unrelated source retains its previous destination and stack balance. Some other sources can still use different clock counts, including FD:2860, FD:2CD4 and some addresses at or above FD:3792. Unobserved encounters remain a timing risk.
* Snes9x matched the 12,400 opening trace records on frames 2500–14899. The street replay matched four full 128 KiB RAM dumps on 53371, 53372, 54582 and 54583. Its longer checkpoint comparison matched 24,851 field records including work RAM hashes.
* Mesen preserved all three active intervals in the table. The returns take 31,886, 25,140 and 19,994 extra master clocks. The observed low bytes of the interrupted instruction addresses are pinned separately. Only expected tiles change across 141 video samples. Of 270 brightness writes, 32 move horizontally by at most 32 clocks on the same scanline during vertical blank.
* The 10 shortcut routes match on 9,460 state samples and 784 video samples. The test checks all 49 shortcut and cancel menu masks using the actual screenshots. They include five actors and four rows. The 2,800 samples in the Defend comparison are part of that 9,460 total.

Run `python3 -B -m unittest tests.test_battle_response_guard` for the corrected dispatch and the rejected candidate. To repeat the paired recordings in a fresh folder, use the following code with the local project inputs available.

```python
from tools import battle_response as b, chestnut as c

base = c.release_images()[0]
trial = b.guarded(base)
assert b.r.sha(trial) == b.GUARDED
root = b.r.WORK / "chestnut-spells" / "repeat-turns"
for side, image in (("control", base), ("trial", trial)):
    b.record(root / side, image)
    b.record_shortcuts(root / side, image)
report = b.gallery(root, parent=b.RESTORED, candidate=b.GUARDED, split=True)
```

## Scope of the earlier isolated overlay

The previous untranslated fallback at FA:5E47 redirects to 5E:6200. A name must match the original FD address, the measured actor, the text position 0105 and the original cell count. Earlier translations branch before this fallback. The original renderer runs on all three selected paths. The copy routine preserves the returned registers and uses the existing Birch corner tiles. The guard verifies the original source words, Steam strings, dispatch and free mirror at 5E:6200–67FF. The shortcut region starts at 5E:6800. The spoken-command hooks remain intact.

The parent is `edea8c38bcf82ea50ba1006414d4894b927cdf61a4e8ab039d50094c27cf0d0a`. The isolated trial is `a141098194fa1bdc44cd1c4a44a64851d2057573ea54be6f6d9b92b20d7d345e`.

## Evidence

* The sampled battle and party data, random cursor and encounter state match on 2,800 frames. Both opponents reach zero HP by the reward check on frame 11915.
* The nine draw probes retain their frames, source and CPU registers. The three returns are 31,858, 25,118 and 20,058 master clocks later. Each direct-page sample differs only in the interrupted program counter’s low byte. The verifier pins the six observed return addresses.
* All three labels occupy 35 video samples each. The 141 complete video observations include 20 KiB of VRAM, all sprite and palette bytes and layer settings. Only the three expected panels change. The 270 brightness writes retain the same scanlines and values. Of these, 34 shift horizontally within vertical blank, by at most 36 clocks.
* Ten controller shortcut routes and eight spell regression cases compare the earlier observed data. Those spell cases include assisted alternate school, actor and spell list setups. Four spell cases show 78 horizontal brightness timing differences with a maximum of 26 clocks. Their scanlines, writing frames and values are unchanged. These changes are pinned by case. No spell title or other sampled state differs in these cases.

These checks cover the stated encounter. Other formations, action sources and turn sequences still need testing.

## Reproduce locally

Run `python3 -B -m unittest tests.test_battle_response tests.test_battle_shortcuts`. For the isolated pair, `gallery(additional=True)` checks the additional routes against the existing shortcut captures. To collect a new pair with those routes, use a new folder.

```python
from tools import battle_response as b

root = b.ROOT / "repeat"
base = b.CART.read_bytes()
trial = b.apply(base)
b.replay(root, base, trial)
b.record_shortcuts(root / "trial", trial)
for side, image in (("control", base), ("trial", trial)):
    b.record_spells(root / side, image)
report = b.gallery(root, additional=True)
```

For an integrated shortcut image, use `trial = b.join(base)`. Run `b.replay(root, base, trial)` and `b.gallery(root, parent=b.r.sha(base), candidate=b.r.sha(trial))`. This compares only the three new actions and the earlier Defend selection. For optional extra checks, supply `additional=True` and the corresponding shortcut trial path as `prior`.

## Dogwood action timing and a third enemy

[Ten commands and three actions](../work/dogwood/gate/actions/index.html) · [Timing probes](../tools/battle_response_items.py) · [Actor selection](../asm/battle_response_time.asm) · [Faye name trial](dogwood-faye.md)

In two assisted item routes the first Dogwood panel integration changed the timing of a memory clear. The first changed samples were at 14324 for item 0 and 13515 for item 6. Retaining the original preparation for the first two labels and then copying every tile took too long. The timed renderer starts one glyph later, adjusts the cursor and restores the draw state before copying the English tiles. This works only for the two checked sources, whose first glyphs both occupy one byte. The test retains the original failures alongside 14,506 matched samples on the corrected pair.

The `timed` variant produced `71da7c38` on the unmodified Dogwood story parent `8eed6e65`. Its Wind Dart gate recognized 15A6. The subsequent `wind` variant also recognizes 15B5, where Faye can cast Wind Dart after an assisted Faerie Stone setup. A repeated untaken branch keeps the original high-source path length for FD:3C92 on Monika’s route. Monika’s recorded command trace and state stream then matched the older recording. The provisional `a3c5e3d9` trial and the separate story-gate parent `a0839c6b` remain distinct inputs.

With `wind` on the story-gate parent the output is `ab737b80`. The measured returns for Conserve Strength and Wind Dart now match the original master clocks. Rapid Volley still takes 19,994 extra clocks. All three active frame ranges and measured margins remain as shown above. Nine of 270 brightness writes moved horizontally in vertical blank by at most 32 clocks. The third enemy’s Wind Dart shows the same mask and 27 / 28 spacing. The 5,770 Snes9x samples match through the return to the field. The actor name itself remains Japanese here.

Run `python3 -B -m unittest tests.test_battle_response_time`. To repeat these captures in a fresh local directory, use the following calls.

```python
from tools import battle_response as b, battle_response_items as items
base = (b.r.WORK / "dogwood/gate/baseline.sfc").read_bytes()
trial = b.wind(base)
root = b.r.WORK / "chestnut-spells/repeat-gate"
b.record_guarded(root, base, trial)
items.record_wind(root)
report = b.gallery(root, parent=b.r.sha(base), candidate=b.GATE, split=True)
```
