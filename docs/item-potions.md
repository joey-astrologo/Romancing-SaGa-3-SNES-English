# Potion names in battle

[Paired command and action screenshots](../work/item-potions/index.html) · [Use and cancellation fixtures](item-help-use.md)

This private trial applies to the Inventory + weapon names image `61525b1d` only. It produces `141d5635`. No public build is changed.

## Coverage

The local Steam slot, Japanese name, extracted English name and Unity name agree for all eight item records at `FD:0280–02BF`. Steam string IDs are one greater than SFC slot IDs. Three complete names fit the original two-row tile strips with outlined Bold.

| SFC | Steam | Source | English | Advance | Native space |
| --- | --- | --- | --- | --- | --- |
| 00 | 1 | 傷薬 | Balm | 26 px | 32 px |
| 03 | 4 | 万能薬 | Panacea | 45 px | 48 px |
| 04 | 5 | 石化回復 | Depetrifier | 59 px | 64 px |

Quality Balm needs 67 pixels in 64, Supreme Balm 74 in 64, Faerie Stone 68 in 48, Celestial Dust 76 in 64 and Everfrost Crystal 95 in 64. These remain unchanged. A wider version would need separate checks of the command maximum, action frame placement and any adjacent labels. No names have been shortened.

The [assembly](../asm/item_potions.asm) chains the existing `C2:3813` and `C2:CC78` callees, then checks the eight-byte FD record, staging position, width and command row. It restores the original checkerboard and left rail while copying the two tile strips. The right rail stays untouched. Code starts at `5D:0000` and art occupies `5D:0200–049F`. The builder checks the original mirror through `5D:06FF`, source records, hooks and both checksums. The source item bytes and measurement loops are unchanged.

## Gameplay and timing

The [observer](../tests/mesen/item_potions.lua) reuses the existing assisted Gwayne route. Balm and Panacea use the same controller sequence and have the same 2,049 sampled frames as the joined Inventory control. For the third pair only, both equipped items become Depetrifier before combat. No HP or combat state is forced during battle.

* A opens targeting, B cancels and A selects the item again. No slot is consumed by canceling. Balm and Panacea each consume two equipped slots. Their second doses restore 400 → 500 and 389 → 589 HP respectively. Both return to Punch.
* Gwayne acts first during the Depetrifier run. The first dose restores 693 → 893 HP and the second slot remains intact. These routes leave status cures and victory write-back untested.
* All three pairs match on every logged state and 68 sampled 128-byte actor records each. Thirteen changed panels match the expected 2bpp staging buffers, foreground and outline. Other observed staged records, screen borders, target images and sampled surrounding pixels match the control.
* In Balm only, the actor-name renderer and inner width check at `7E:F301` begin at frame 8468 instead of 8467. A later actor lookup at `7E:F300` begins at 9191 instead of 9190. This is an internal timing difference. The 38 complete video RAM snapshots across frames 8462–8480 and 9186–9204 prove both uploads reach VRAM on their original frames, 8470 and 9194. The only differences are the 98 changed Balm tile bytes on each visible frame. The item draw completions and combat state agree. No artificial delay is needed.

The tested actor is Katarina in this formation. Other actors, alternative panel origins and wider lists need their own coverage.

## Replay

Run `python3 -B -m tools.item_potions` to recheck the local captures and write the gallery. Use `python3 -B -m unittest tests.test_item_potions` for source, layout and optional capture tests. A fresh six-run comparison uses two Mesen workers and the private joined Inventory control.

```python
from tools import item_potions as p

control = p.weapon.apply(p.weapon.CART.read_bytes())
root = p.ROOT / "fresh"
p.replay(root, control)
p.gallery(root, p.verify(root))
```
