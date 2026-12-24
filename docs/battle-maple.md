# Doppelslasher announcement

[See the Gwayne encounter](../work/battle-maple/i/menus6E6/speech.png) · [See the rooftop encounter](../work/battle-maple/i/menusA16/speech.png) · [Earlier command work](battle-cedar.md)

Maple displays **Doppelslasher!** in the speech bubble during Katarina’s two [assisted boss encounters](post-combat.md). The full Steam name uses the approved Bold font. The game still draws the exclamation mark. Both command menus and all 126 recorded action and HP updates match Cedar on the same frames.

| Fight | Announcement start frames | Return frame | Remaining WP | Victory reply pause |
| --- | --- | --- | ---: | ---: |
| [Gwayne](../work/battle-maple/i/menus6E6/trace.tsv) | 8397, 9147, 10140, 10647 | Same frame | 75 | 11541 |
| [Abyssal Naga](../work/battle-maple/i/menusA16/trace.tsv) | 9486, 10312, 10955 | Next frame | 63 | 12727 |

## Reusing the existing bubble

The SFC name 分身剣 at FD:28CE occupies three glyphs. A regular expansion from five to seven cells moved the next damage event by one frame. Even an additional six-cell window drawn with a full background fill delayed the first rooftop label until frame 9487. The [new routine](../asm/battle_maple.asm) uses the following three calls.

1. C2:CBFF recognizes the technique, the first combat action at 153D and the observed formation coordinates at 164E. It leaves the native scratch count at three and returns four to the caller. The two native padding cells bring the total to six.
2. C2:CD06 verifies the resulting window at 0D13. It calls the existing frame routines in bank FE for all edges and the two rightmost interior cells. The English label covers the other three cells completely. Skipping those fills brings the rooftop draw back to scanline 219 of frame 9486. The native routine at FE:A4D0 remains intact.
3. C2:CC1A copies two 160-byte strips at 7E:9CF0 and 7E:9EF0. It advances the origin to 0D14 so the following native exclamation mark lands at x=204, clear of the final letter. Other announcements retain the [earlier handlers](battle-brook.md).

These hooks cover the tested action, skill and position. Coverage of other speakers and formations is open. The code and tile data occupy EA:0F80–0FFF, D9:FAD0–FB3D and D9:FEC0–FFFF. The builder guards the original record, hook sites, actor lookup and the frame assembly. The frame path uses the bank-local returns at FE:A686+1, FE:A712+1 and FE:A50F+1. Changes to the native code require a fresh trace.

## Rechecking the result

Run `python3 -B -m unittest discover -s tests -p test_battle_maple.py`. To collect fresh emulator evidence, use a new directory and the [boss fixture](../tests/mesen/cedar-boss.lua).

```python
from pathlib import Path
from tools import battle_maple, cedar_build, post_combat

root = Path("work/maple-boss-recheck").resolve()
base = cedar_build.build()
trial = base[0], battle_maple.apply(base[1]), *base[2:]
for side, build in (("control", base), ("trial", trial)):
    folder = root / side
    folder.mkdir(parents=True)
    post_combat.capture(folder, build, ("menus",), cedar=True)
    for key in post_combat.SCENES:
        post_combat.verify_case(folder / ("menus" + key), key, "menus", build)
for key in post_combat.SCENES:
    print(battle_maple.verify(root / "control", root / "trial", key))
```

The [verifier](../tools/battle_maple.py) checks both complete command screens, the seven announcement start and end frames, and both initial 1 KiB staging buffers for each first announcement. It predicts the complete screenshot using the existing corners shifted 14 pixels left, all 380 Bold ink pixels, the native nine-pixel exclamation mark, and the unchanged scene outside the window. The two full standalone event traces also matched Cedar byte for byte.

## Remaining combat panels

A read-only diagnostic replay logged the caller, source, origin, cell count and current action. It took an additional screenshot 18 frames after each call. The [Gwayne](../work/battle-maple/feedback/menus6E6/labels.tsv) and [Abyssal Naga](../work/battle-maple/feedback/menusA16/labels.tsv) traces expose two separate panels during enemy turns.

* C2:C9E2 draws the attacking enemy at bottom left. Gwayne uses FD:0EF8, origin 1504 and six cells. The Naga uses FD:12B0, the same origin and seven cells. The existing [target selector](target-cedar.md) uses different coordinates, counts and timing.
* C2:CC78 draws the enemy action at top left. The same call also draws Katarina’s Mirage Blade at top right during the last rooftop turn. Check the source bank, action owner and placement before sharing a renderer.

| Capture and source | SFC name | Steam candidate | Bold width | Aligned field |
| --- | --- | --- | ---: | ---: |
| [8714 · FD:3846](../work/battle-maple/feedback/menus6E6/8714_C2CC78_FD3846_0105_0002_1597_A7.png) | 電撃 | Lightning Pierce | 87 | 32 |
| [9464 · FD:363E](../work/battle-maple/feedback/menus6E6/9464_C2CC78_FD363E_0105_0004_1597_73.png) | 巻き付き | Windup | 37 | 64 |
| [9247 · FD:3788](../work/battle-maple/feedback/menusA16/9247_C2CC78_FD3788_0105_0002_1597_94.png) | 凝視 | Gaze | 27 | 32 |
| [9805 · FD:3828](../work/battle-maple/feedback/menusA16/9805_C2CC78_FD3828_0105_0004_15A6_A4.png) | 猛毒ガス | Deadly Fumes | 73 | 64 |
| [10177 · FD:3616](../work/battle-maple/feedback/menusA16/10177_C2CC78_FD3616_0105_0002_1597_6F.png) | 尾撃 | Tail Swipe | 55 | 32 |
| [10631 · FD:37A6](../work/battle-maple/feedback/menusA16/10631_C2CC78_FD37A6_0105_0003_15A6_97.png) | 超音波 | Ultrasonic Wave | 86 | 48 |
| [11828 · FD:380A](../work/battle-maple/feedback/menusA16/11828_C2CC78_FD380A_0105_0008_1597_A1.png) | ポイゾンスピット | Spit Venom | 60 | 120 |
| [12025 · FD:28B0](../work/battle-maple/feedback/menusA16/12025_C2CC78_FD28B0_0105_0003_153D_18.png) | 残像剣 | Mirage Blade | 69 | 48 |

The aligned width runs from the first tile at x=32 to the start of the right border for left-aligned panels. The right-aligned player panel starts at x=200. Windup and Spit Venom require review because the corresponding remaster Japanese records read まきつき and ポイゾンスピッド. These observations do not change any of these panels.

## Victory messages still in Japanese

A second read-only replay caught the short windows after combat and before the reply. [Gwayne’s reward trace](../work/battle-maple/reward/menus6E6/labels.tsv) and [the rooftop trace](../work/battle-maple/reward/menusA16/labels.tsv) record calls to FE:AADA. Each full event trace matched the Cedar baseline byte for byte. The frame numbers in this table identify the draw call. The linked pictures show the settled window 16 frames later.

| Draw frame | Observed message and source | Remaster correspondence |
| --- | --- | --- |
| [11185](../work/battle-maple/reward/menus6E6/11185_FEAADA_FD9A56_0D10_0009_153D_01_16.png) and [12412](../work/battle-maple/reward/menusA16/12412_FEAADA_FD9A56_0D10_0009_153D_12_16.png) | 技の力がアップ！ at FD:9A56 and FD:9A5E | System 326, “SP Increased!” The SFC cost panel labels this pool WP. |
| [11199](../work/battle-maple/reward/menus6E6/11199_FEAADA_FD9A72_0604_0005_154C_FF_16.png) | 竜鱗を / 手に入れた at FD:0960, FD:9B26 and FD:9A72 | System 339, “You receive / {I_NAME}!” Item 220 is Dragon Scale. |
| [12439](../work/battle-maple/reward/menusA16/12439_FEAADA_FD9AA4_0409_000C_154C_FF_16.png) | 76オーラムを手に入れた at FD:9AA4 | System 340, “You gain {A_GAINED} aurums.” Keep the displayed value dynamic. |

The skill-point gain uses two calls in one nine-cell speech bubble. The item message uses two rows and a separate particle. A future implementation can replay both rewards through the same encounters while retaining the original action and HP checks. The currency source and placement of the digits need a separate check before reordering the sentence.
