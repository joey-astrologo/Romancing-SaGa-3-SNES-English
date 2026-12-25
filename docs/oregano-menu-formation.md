# Army formation prompts and the two rendering modes for orders

[Before and after](../work/oregano-menu/formation/guarded/index.html) · [Selectable rows](../work/oregano-menu/formation/guarded/trial/first_formation.png) · [Code](../tools/oregano_menu_formation.py) · [Checks](../tests/test_oregano_menu_formation.py)

The two battles in Khalid’s cold Snes9x route show the same prompt and list. The private layer retains Steam’s exact text. Battle 58 at FD:C85D puts “Please select a” and “combat formation!” on the existing two lines. Their Bold widths are 82 and 95 pixels. The seven and eight original glyphs advance by 14 pixels each. Using the 16-pixel command-list advance caused adjacent letters to merge. The final strips use the original 14-pixel advances and match all 791 intended ink pixels.

The menu then shows FD:5740 and FD:5788. These are slots 0 and 6 in the 12-byte formation table. They match Steam `army_formations` 1 and 7. “Column” and “Echo Ctr” retain Steam’s spelling and abbreviation and match 397 more pixels. The controller takes Column in both battles. The other row appears in both captures, without activating it. Other formations are outside this test.

## Two different uses of the same order records

The first [six commands](oregano-menu.md) use C3:1C77 and 16-pixel cells. The message token `38` at FD:C6EE also reads an order. Its dispatch at C3:090C goes to C3:0C9D and calls C3:0677, still with the message’s 14-pixel setting. Feeding this path the 16-pixel version causes overlap. The guard at 68:B619 accepts the menu masks only for mode byte `$03ED = 1`. Mode 0 keeps the native Japanese glyph source. The code for this guard occupies 68:D000–D04A. The prompt and list use the previous native branch at 68:B659, a helper at 68:BC00 and two indexed tables and masks within 68:BD00–BEFF and 68:CA00–CFFF.

| Learned during | Order slot | Steam | Without guard, diagnostic only | Guard applied |
| --- | ---: | --- | --- | --- |
| Goblins | 42 | Rear March | [Overlapping inserted text](../work/oregano-menu/formation/orders/unprotected/one-b.png) | [Japanese retained](../work/oregano-menu/formation/orders/restored/one-b.png) |
| Godwin | 32 | Swift March | [Overlapping inserted text](../work/oregano-menu/formation/orders/unprotected/two-b.png) | [Japanese retained](../work/oregano-menu/formation/orders/restored/two-b.png) |

The independent guard tests introduce only the two extra orders in a diagnostic image. The unprotected version changes three screenshots. The guarded version matches all 27 original captures, including the English army commands, all 19,700 battle RAM hashes and the full campaign trace. A future translation of battle 43 needs the names from the live leader token and the learned order in 14-pixel cells.

## Proof

The guarded control starts with Parsley and the six commands. Its SHA-256 is `8d7069db50fa4fcf4b41fb3cd92f8462820a6e5d2c96367bd9dfd42271220ee4`. The guarded formation trial is `6dbeac0965df3f5fd9e25af923302f064321e88f80b9ae163a023e8e65dbb62f`. Applying the guard after the formations yields identical bytes. An earlier unguarded recording with the same six commands is retained in [final](../work/oregano-menu/formation/final/index.html).

* The 49,130 campaign records agree, as do 19 unaffected screenshots and all pixels outside the four changed text panels.
* The 19,700 battle samples include 2,309 frames with changed graphics or retained staging data. Each affected source address has its ink reconstructed in both languages. Each capture pins the two 224-byte strips and the renderer scratch bytes. RAM outside those regions must be identical. The selection text survives another two frames in the drawing buffer after the script reaches FD:D795. Both runs return to Loanne.
* This comparison covers the two natural battles and prompt and selection states on that schedule. It does not prove behavior for other army campaigns.

Use `python3 -B -m unittest tests.test_oregano_menu_formation` to verify the archived captures. To reproduce in a new folder use the following calls.

```python
from tools import oregano_menu_formation as f, parsley
root = f.ROOT / 'fresh'
before = f.guard(f.menu.apply(parsley.read()))
image = f.apply(before)
f.replay(root / 'pair', before, image)
f.gallery(root / 'pair', before, image)
f.record_cases(root / 'orders')
f.check_cases(root / 'orders')
```
