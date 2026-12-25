# Spell vendor

[Combined Dill screenshots](../work/dill/aligned/vendor/index.html) · [Combined measurements](../work/dill/aligned/vendor/checks.json) · [Earlier comparison](../work/dill/wide/vendor/index.html) · [Isolated comparison](../work/dill-menu/paired-full/index.html) · [Overlay](../tools/dill_menu.py) · [Loader](../asm/dill_menu.asm) · [Mesen controller](../tests/mesen/dill_menu.lua) · [Tests](../tests/test_dill_menu.py)

The high-resolution spell shop has its own school list, price line and school-change warning. Sage already displayed English spell names and descriptions. This change keeps those readers, the native currency sign and all number placements.

## Text and fit

The lookup checks Japanese and English strings from the local Steam system table. All six schools use three 16-pixel cells with the project’s Bold metrics.

| Steam system ID | Original | English | Width |
| --- | --- | --- | ---: |
| 816 | 蒼龍 | Soryu | 31 px |
| 817 | 朱鳥 | Shucho | 38 px |
| 818 | 白虎 | Byakko | 39 px |
| 819 | 玄武 | Genbu | 33 px |
| 820 | 太陽 | Solar | 28 px |
| 821 | 月 | Lunar | 31 px |
| 848 | 封印する | Forget | 36 px |
| 807 | が必要です。 | required. | 47 px |
| 836 | はい | Yes | 21 px |
| 21 | いいえ | No | 15 px |

The SFC spells menu uses いいえ. Steam system 835 also says No, but its Japanese is だめ. The source check therefore uses system 21. The [X button hint](../work/dill/aligned/vendor/list/trial/855.png) is an SFC-specific translation. The original instruction Xボタン：ステータス画面 fits as “X: Status Screen” in 91 pixels. [Pressing X opens Status](../work/dill/aligned/vendor/status/trial/1035.png). B returns to the same vendor and the shoulder buttons switch party members.

**Editorial review.** Retain “X: Status Screen” for the SFC-specific hint unless the menu terminology changes. A search of all local Steam strings found no ステータス rows and no matching Status menu command. Steam system 390 and 410 both call 能力値 “Attributes.” This is a different Japanese term and describes part of the destination screen. The SFC X shortcut opens the full party status display, including equipment ratings, title, sex, HP, LP, WP and MP. The translation keeps the original button and destination explicit.

Steam 830 supplies the complete warning. Its first line takes 198 of 208 pixels. The second takes 116–127 of 128 pixels, with [Byakko](../work/dill/aligned/vendor/byakko/trial/1155.png) the widest. The warning uses the **old** school, even while the heading and selected spell show the new one. The original blue highlight covers just the old Japanese name. For English, the blue highlight covers the old school and “-based spells.” The map assigns a palette per cell, and this placement lets the hyphen follow every name at its normal width. “all” stays black. No extra question was added to Steam's two-line text. Both Yes and No retain their original positions, selected color and behavior.

## Scope

Mode 6 dispatches through C5:37A9 to C5:497D. The changed instructions fall between C5:4B02 and 52FE. C5:4B0B uploads the six schools in one block. C5:4B2C supplies the price suffix, X hint and Forget. C5:51C4 draws the list after calculating availability, including the two original selling lists each for Solar and Lunar. The selected heading uses the same three-cell artwork. C5:4E82 stages all 30 warning cells, with the old school from direct-page byte 49 selecting an eight-cell line. The price lookup, spell IDs, checks on compatible schools, payments and changes to party data are untouched.

The reserved addresses are 65:8200–9140 inclusive. The 110-byte routine starts at 8200, the eight selector bytes at 8280 and the single-plane masks at 8300. One final zero byte makes the last word read safe. The overlay checks the original Japanese mirror, direct references, source text and code digests. The driver records reads of the new selector and graphics ranges. These checks cannot exclude every possible indirect read on untested paths.

The first upload grows from 768 to 1,152 bytes at VRAM word 21F0. It occupies bytes 43E0–485F, including the old Forget cells. The new Forget moves to the existing second block at 6EA0–731F. Both transfers finish before active display. The warning occupies 6220–699F. On return to the field, the old vendor map can remain offscreen for a short time and bytes 7000–731F remain in unused graphics memory. The verifier predicts those bytes and their map references and checks complete frame images after exiting.

## What the paired runs exercise

All eleven Mesen comparisons start from the same real SRAM after Katarina recruits Souffle. The driver selects the native mode and location index at the first field-menu dispatch. The next field menu opens normally. The runs demonstrate the menu controls and effects. They do not demonstrate walking to each vendor.

| Route | Checks |
| --- | --- |
| Buy | Learn Snooze. Funds fall from 2,100 to 1,800, Soryu reaches level 1 and the first spell slot receives AB. |
| Forget | Buy Snooze, choose Forget and remove the spell. The school level remains 1. The 300 aurums stay spent. |
| Poor | Wrap to Thunderclap at 2,800. Attempting to pay with 2,100 leaves funds and spells unchanged. |
| Status | X, B, R, L, inspect the spell list, cancel and exit. Both Katarina and Souffle use the same three-school vendor. |
| List | An assisted availability mask of FA selects one of each school. Open all six, check prices, cancel each and exit. |
| Decline | Supply a Soryu spell. Select Shucho, move from Yes to No and confirm. The old spell and funds remain intact. |
| Change | Supply a Shucho spell. Accept Soryu. The old school and spell are replaced, and the shop deducts 300. |
| Byakko, Genbu, Solar and Lunar | Supply a spell and one level of the named school. Reach the corresponding warning and cancel with B. |

Each set checks 16,931 states, 31,024 writes to screen brightness, 531 calls, 218 complete VRAM, sprite, palette and party snapshots and 97 matched pictures. The 14 larger uploads end at scanline 234 instead of 232. All changed scanlines fall within vertical blank. The largest sampled shift between calls is 3,220 master clocks. The input, shop calls, amounts, actor state and field transitions stay on the same frames.

Mesen’s screenshot function can sample a nearby animation frame. The checker requires the same tick on both sides within four frames of the nominal picture, compares the source and English foreground pixels with their tiles, and checks all surrounding pixels. Outside the vendor it requires an identical complete picture. PNGs sampled 75 frames after closing the vendor or the ordinary field menu can show different phases of the brightness fade. On aligned Dill, 11 of the 22 transition PNGs were byte-identical. Their raw graphics data and brightness schedules are still checked. A further snapshot 60 frames later checks the settled picture for each transition.

| Pair | Control SHA-256 | Trial SHA-256 |
| --- | --- | --- |
| Isolated | `ab79bde180049ab0ec4b70f2520f5a80ca83e8a42b8c61bfcc824d38cf5af3e1` | `d293363560d88722c1328a874e5900df6b83ea9f6554c6928d629c896c778aeb` |
| Aligned Dill | `870fc5709f9c93e7e4d6376690118174638598e4b81296f3b01bf05466685492` | `b617e79188f75248a37869d1c00f36dce4f2fa5a68955dd31717ffaa24585743` |
| Earlier Dill | `c9d8dbf5cd3c96007db9b2f44971bff30fd8d087e3a577460287ac0b4d0be1d0` | `5ea789a9e92376b79213853fe7f12565f26415be6812f9b29d508ef3dc729ab3` |

The 22 final controller and hardware traces match their isolated counterparts byte for byte. During one Genbu recording Mesen sent three additional events after the frame 2040 completion marker. That recording remains under `work/dill/aligned/vendor/trailing/genbu`. A fresh run matched the original through completion, including all sampled memory, and ended at frame 2040.

## Separate Skills and Spells check

The first combined trial used `work/dill/wide` as its root. The [older Skills and Spells driver](../tests/mesen/larch_levels.lua) detects `/wide/` anywhere in the output path. Consequently the ordinary Skills and Spells captures both received the assisted boundary values intended for the separate wide-number case. At frame 13430 the driver sets each actor's five weapon levels to 0, 9, 10, 50 and 99. It also changes Julian's HP, LP, WP, MP and two school levels. The regression reconstructs the 1,280-byte party block for each case. It reproduces all 37 differences in the first Skills and Spells samples relative to aligned Sage. The intended wide fixture already has those values and its party block matches exactly.

The extra digits change the last brightness write from scanline 250 to 252 on frames 13475 and 14013 in Skills, and 13505 and 14043 in Spells. These are the only differing lines in those traces. This diagnosis applies only to the rejected recordings. The release check still requires the original scanlines. The vendor driver uses the immediate parent of each control or trial directory, so all eleven vendor modes used the correct fixtures on both combined builds.

The new `work/dill/aligned` path confines the override to the intended wide-number case. All 3,036 VRAM, party and sprite snapshots across Skills, Spells and wide match aligned Sage exactly. The unmodified beam logs including the horizontal clocks, menu draw calls, state logs and event traces also match byte for byte. The regression checks these files independently of the vendor replay. The original `tools.sequoia.panels` verifier also passed using the independent dispatch recordings, covering 42 panels and 22 lists. No scanline exception or cartridge change was needed.

## Replay

With local fixtures, WLA-DX and Mesen installed, use a fresh destination.

```python
from tools import dill_menu as m
control = m.base()
trial = m.apply(control)
folder = m.ROOT / "repeat"
m.replay(folder, control, trial)
report = m.gallery(folder, control, trial)
```

To recheck the combined recordings without creating files, run the following.

```python
from tools import dill
checks = dill.menu.verify(dill.FINAL / "vendor", dill.read("no_menu"), dill.read())
```

Run `python3 -B -m unittest discover -s tests -p 'test_dill_menu.py'` for the masks, guards, payment and available local recordings.
