# Inventory recipient attributes

[Side-by-side Mesen captures](../work/ash-digits/index.html) · [Builder and verifier](../tools/ash_digits.py) · [Assembly](../asm/ash_digits.asm) · [Observer](../tests/mesen/ash_digits.lua)

This private trial starts from Ash `5b6124b1` and produces `906f94c1`. It changes Strength, Dex, Agility, Stamina, Magic, Will and Charm on the [item recipient screen](item-target-join.md). The field Equipment screen, defense and weapon levels keep their current layout. No release files have changed.

## Placement

The original pair occupies two 16-pixel cells in columns 21 and 22. Each compact numeral uses the [HP figure masks](digits-alder.md), centered in ten pixels. At the 512-pixel resolution the two eight-pixel masks begin at x344 and x354. The regular units mask moves one pixel left and the tens mask moves five pixels right. Both fit their respective 16-pixel cells. The single-digit case keeps the tens field blank and the units aligned. The red 6 on Julian's assisted character record exercises both.

The isolated Inventory copy at 5D:F694 calls the existing decimal formatter before remapping the two upper and two lower tile numbers. It reads the effective value calculated at 7E:4F81 plus the row index. The original color routine still reads the modifier at 7E:4F88 plus the index. No stat calculation, equipment modifier or actual character data is patched. The supported display range is the native two-digit field, 0–99. Unit tests cover all 100 values and three palette selectors. The in-game recordings exercise a subset of values and two colors.

## Transfer timing

Putting the extra 1,216 bytes into the second transfer produced an intermittent black top edge during group healing. The retained layout loads the numerals with the first transfer and uses the original 1,728-byte second transfer for the English labels. The code adds no new wait. On the group route the masks are already in video memory at 9490 and the first attribute references appear at 9491. Both the control and trial update to Julian at 9589.

| VRAM byte range | Contents |
| --- | --- |
| 2000–253F | Existing titles, gender and points |
| 2540–277F | Nine tens digits, 1–9 |
| 2780–29FF | Ten units digits, 0–9 |
| 2A00–30BF | Existing labels shifted up by 76 tiles |

The inventory list reuses this tile area when the recipient window closes. The full capture at frame 10110 requires those tiles to match the control again. The hidden recipient map retains its changed references until a later redraw.

The code occupies 5D:FA00–FAB4. It reuses the original recipient map at 5D:B6C0, places the new masks there and moves the updated map to 5D:BB80–BC5E. New storage matches the original mirrored bytes before patching. The builder pins the complete Ash parent and the exact calls being replaced. Neither the spell fixes nor the forest item allocations use these addresses. The two item redraw calls at C5:788C and C5:777C now enter the private Inventory copy. The latter returns via 5D:FA53 on the stack. The wrappers recognize this return address to skip both static uploads on all 80 recovery refreshes. Those refreshes send the original 1,344 dynamic bytes. The initial selection and switching recipients load both packets. Changing the call stack requires retesting that distinction.

## Paired checks

Each Mesen boot uses the [existing assisted item route](../tests/mesen/item_target.lua). The harness supplies inventory and point values before entering the menu. It preserves regular cancel, confirmation, use and exit inputs. The four cases cover Skill Salts, a Twig of Life, selecting Julian and group recovery with a Barrier Stone.

* 10,564 frame records matched for clock, random cursor, positioning, input state and item count. All 316 party and inventory snapshots matched.
* The observer read all seven attribute pairs on 603 consecutive frames in each case. It also checked every write to the display brightness register during those frames. All 2,412 paired blanking intervals finished inside vertical blank. The latest unblank in each pair matched at scanline 258, horizontal clock 1076 or 1082.
* The checks compare 36 visible screens, 298 transfer snapshots, 192 group point maps and all four complete video memory sets before, during and after use. Screenshots can show a neighboring animation tick. Portrait motion and active point animations are excluded from the surrounding pixel comparison. The seven attribute values and their colors are checked separately on every sampled screen.

These results cover the recorded assisted party and input sequences in Mesen. Other parties, unsupported title fallbacks, unrelated menu modes and physical hardware remain untested.

## Reproduce

Run `python3 -B -m unittest tests.test_ash_digits` to check local evidence. For new captures, choose an unused root and run the following from the repository root. The driver uses up to two Mesen workers.

```python
from tools import ash_digits as digits

base = digits.joined.CART.read_bytes()
trial = digits.apply(base)
root = digits.ROOT / "repeat"
digits.replay(root / "pairs", base, trial)
print(digits.verify(root / "pairs", trial))
print(digits.gallery(root))
```
