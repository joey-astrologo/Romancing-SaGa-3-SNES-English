# Equipment detail numbers on restored Chestnut

[Full screens](../work/chestnut-equipment/pairs/index.html) · [Enlarged sign comparison](../work/chestnut-equipment/pairs/signs.html) · [Shoulder switching](../work/chestnut-equipment/pairs/shoulder.html) · [Builder and checks](../tools/chestnut_equipment.py) · [Assembly](../asm/chestnut_equipment.asm) · [Mesen route](../tests/mesen/chestnut_equipment.lua) · [Tests](../tests/test_chestnut_equipment.py)

Both private variants use the approved ten-pixel advance for E01–03. They cover the two totals, attack or armor details, counts in the equipment picker and signed changes. The existing recipient panel uses its own atlas. Japanese item help, English names, the Bold font and the [journal](sycamore-events.md) are unchanged.

| Variant | Digest prefix | Gap to one digit | Gap to two digits |
| --- | --- | --- | --- |
| Restored Chestnut | 435fca6b | Original | Original |
| A, signs fixed | 829a359b | 6–8 px | 12–14 px |
| B, signs four pixels closer | ba36a904 | 2–4 px | 8–10 px |

The measured gaps are for the examples in the comparison. I recommend B because the sign stays visually attached to the value and even the widest digit retains two clear pixels. Both preserve the original one-cell adjustment for values smaller than ten. The plus and minus symbols retain every original ink pixel. The larger gaps for double digits reflect the alignment of a right-justified pair within two 16-pixel cells.

## Scope and restoration

A first diagnostic using the recipient atlas directly showed fragments of names. The equipment list uses map 5400 and a different character base. It needs its own tile references. The local hooks now queue the ten-pixel glyphs from the existing Inventory renderer over 19 unused heading cells at VRAM byte 4320. B uses two more cells for the signs. The second transfer restores them from a reconstruction of the FD:F8FF list and EC font. The 38-cell upload, translated Arms and Armor headings and original signs at ED:BFC0 remain intact.

The native equipment code still computes totals and candidate differences. C5:6714, the original C5:CBA8 formatter and C5:D818 coloring stay unchanged. The local total callers use the original formatted packets. The shared detail and count hooks require ordinary field mode, command zero, map 5400 and a value below 100. The previous Inventory count branch runs first. The 5E:0029 fallback is the only edit beyond C5 and the verified 5D:D000–DFFF mirror. No changes to the menu interrupt, saves or battle response are used.

Restoring the atlas alone left stale references in the hidden equipment map. The final version caches up to four native 11-byte packets and a terminator after the secondary transfer buffer, at 7E:3BEC–3C18 for A or 7E:3C6C–3C98 for B. Selecting an item invalidates the previous detail. On return to the party selector the game sends the original map packets and the original heading graphics. All 65,536 bytes of video memory agree with the control from sample 8794 onward in the tested exits. This check covers the hidden map as well as on-screen text.

## Evidence

Each variant is compared against four Mesen power-on controls. Two routes use ordinary input. Katarina confirms removing the Silk Shirt, or exits while viewing the Greatsword. Another route supplies wide formatter arguments, tests both sign colors and cancels removal. It leaves the actual 3/3 defenses and inventory intact. A separate assisted Inventory route uses the supplies in the [Yew fixture](../tests/mesen/yew_equipment.lua).

Per variant, 7,684 state samples, 6,736 menu waits and 304 snapshots of the 1,280-byte party and inventory block agree. All 528 complete VRAM snapshots match the predicted tile changes or the original image. The two additional transfers occur at 8077 and 8793. The tested displays resume by scanline 253 on entry and 242 on exit. The existing blank transitions outside those transfers retain their frame sequence. A separate assisted shop purchase comparison of B against Chestnut matches 1,098 trace records and seven complete images.

The 54 screen checks per variant compare full frames against the two expected glyph masks, accounting for the blue help-window tint applied next to odd pixels. Mesen can present a neighboring sprite or torch frame. The verifier accepts a complete matching capture within two frames on each side and reports both offsets. It does not exclude rectangles for animated characters. Every integer from 0 to 99 also has an independent mask check against the existing fixed-pitch renderer. The wide fixture demonstrates layout capacity only. These checks do not cover every item, natural six-member recruitment, all shop views or physical hardware.

## Multi-character shoulder buttons

The [switch comparison](../work/chestnut-equipment/pairs/shoulder.html) uses a separate test party. At frame 7800 the driver duplicates Katarina’s underlying record into five extra slots, then supplies the corresponding identity and starting gear for Julian, Ellen, Sarah, Khalid and Mikhail. The game processes the actual R and L inputs, computes the defense totals, draws the names and swaps the active equipment list. This fixture only establishes switching and rendering.

Six R presses wrap from Mikhail to Katarina. L wraps to Mikhail and R returns to Katarina. Both variants match the control on all eight slot changes, 1,621 state samples, 1,427 waits and 66 party snapshots. The 314 VRAM snapshots per variant include the first 25 frames at each switch. The nine equipment uploads resume display at line 253. The heading restoration finishes on line 240 for A and 241 for B. All nine settled attack and defense triplets also agree with calculations from the selected weapon and armor records in the parent ROM.

The pre-entry selector shows six animated portraits. Different Mesen captures of the same control and identical trace presented different poses at frame 8040. A second control recording resolved this without hiding any portraits. Frame 8042 matched exactly in both variants and the second control. The verifier can use a complete nearby image from this extra recording for the selector. The gear frames, including every selected actor, are verified separately.

## Reproduction

Run `python3 -B -m unittest discover -s tests -p test_chestnut_equipment.py` for the existing evidence. To record the full comparison in a fresh directory use

```python
from tools import chestnut_equipment as t

base = t.PARENT.read_bytes()
root = t.ROOT / 'repeat'
t.replay(root, base)
t.shop_pair(root, base)
t.replay_switch(root, base)
print(t.verify(root, base))
print(t.verify_shop(root))
print(t.gallery(root))
print(t.switch_gallery(root, base))
```

The API `t.apply(base, closer=True)` selects B. Omitting the flag selects A. Both SHA checks apply only to this exact restored Chestnut parent. The trial does not update staged builds.
