# Battle actions in Willow

[Compare the turns](../work/willow-preview.html#turns) · [Enemy names](enemy-willow.md) · [Victory messages](reward-willow.md) · [Source records](../tools/action_willow.py) · [Renderer](../asm/action_willow.asm)

The top-left panel now shows three actions on four turns in the two [assisted Katarina encounters](post-combat.md). Each uses the same Bold face as the other English battle labels. Widths include the outline.

| SFC address | Slot | SFC | Steam Japanese | Steam English | Width | Available |
| --- | ---: | --- | --- | --- | ---: | ---: |
| FD:3788 | 148 | 凝視 | 凝視 | [Gaze](../work/willow5/boss/menusA16/action-1.png) | 27 | 32 |
| FD:363E | 115 | 巻き付き | まきつき | [Windup](../work/willow5/boss/menus6E6/action-2.png) | 37 | 64 |
| FD:380A | 161 | ポイゾンスピット | ポイゾンスピッド | [Spit Venom](../work/willow5/boss/menusA16/action-7.png) | 60 | 120 |

The second and third spellings differ between releases. The build checks slot, source offset, cartridge bytes, both Japanese texts and the English record. At C2:CC78 the frame is already in place. The hook checks the source pointer, owner pointer 1597, origin 0105 and cell count. Unmatched calls use FE:AADA. Each replacement writes two rows of tiles into the blank area at 7E:8440 and 7E:8640. Windup and Spit Venom wait 5,500 and 11,000 iterations respectively to retain the measured return frames.

## When the panels appear

On Gwayne’s second turn the English actor label moves the start of Windup from frame 9464 to 9465. Both draws finish at 9465. The [frame comparison](../work/willow-preview.html#timing) checks graphics transfers independently of screenshot latency.

The [Mesen probe](../tests/mesen/willow-windup.lua) samples all 64 KiB of video RAM on each frame from 9456 to 9510. Each active 1 KiB strip must match the staging output verified for its cartridge. The Windup strip at byte offset 4200 is present on frames 9468–9502. The Gwayne strip at 6A00 is present on frames 9471–9505. All other bytes must match Maple. Tests delay a transfer or change an unrelated byte to ensure the verifier rejects both. A further 43 frames cover the first and third Gwayne turns.

## Wider panels

The [remaining labels](../work/willow-preview.html#next) need more space before we can use the complete English names. The [Maple measurements](battle-maple.md) include the aligned interior, accounting for the frame.

| Label | Width | Available | Extra pixels needed |
| --- | ---: | ---: | ---: |
| Lightning Pierce | 87 | 32 | 55 |
| Deadly Fumes | 73 | 64 | 9 |
| Tail Swipe | 55 | 32 | 23 |
| Ultrasonic Wave | 86 | 48 | 38 |
| Mirage Blade | 69 | 48 | 21 |

Mirage Blade uses Katarina’s right-aligned panel. Deadly Fumes and Ultrasonic Wave use owner pointer 15A6. Both require separate checks from the current actor path. The panel verifier checks every unchanged staging byte and every pixel outside the translated fields across all ten action captures.

## Emulator experiment with wider panels

[Compare all five proposed panels](../work/willow-widths.html). The playable ROM keeps these five actions in Japanese. The [experimental recorder](../tests/mesen/willow-widths.lua) makes temporary display writes in Mesen. These writes consume no emulated CPU time, so the experiment can test visual fit and placement while leaving the cost of a cartridge implementation open.

Changing the native width before FE:A414 built the panel moved the first subsequent rooftop attack from 10307 to 10308 and changed later turns. Replacing only the two rows of text after the draw preserved the actions but left the top and bottom edges at their old width. The successful trial uses the original draw, replaces both text rows, moves the right corners and extends the two horizontal edges at 7E:8240 and 7E:8840. For Mirage Blade the game also needs the new count for the right alignment calculation after C2:CC7C. Restore the original count at C2:CCA4.

| Action | Native cells | Trial cells | Measured trial interior | Spare pixels |
| --- | ---: | ---: | ---: | ---: |
| Lightning Pierce | 2 | 6 | 88 | 1 |
| Deadly Fumes | 4 | 5 | 80 | 7 |
| Tail Swipe | 2 | 4 | 64 | 9 |
| Ultrasonic Wave | 3 | 6 | 88 | 2 |
| Mirage Blade | 3 | 5 | 80 | 11 |

The six-cell frame reserves half a cell at the right. The [verifier](../tools/willow_widths.py) checks every white and outline pixel, the solid parts of all corners, both long edges and the unchanged surrounding picture. Both Ultrasonic Wave draws are covered. Both battle traces, scripts, actor calls, action calls and reward calls match Willow. Reproduce the experiment after the main preview run.

```sh
python3 -B -m tools.willow_widths --base work/willow5
python3 -B -m tools.willow_widths --recheck work/willow/guide3
```
