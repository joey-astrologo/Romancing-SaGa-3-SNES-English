# F03 · Events journal

[Standard Juniper comparison](../work/sycamore-events/juniper-full/index.html) · [Expanded comparison](../work/sycamore-events/profile-full/index.html) · [Restored Chestnut comparison](../work/chestnut/restored/journal/index.html) · [Code](../tools/sycamore_events.py) · [Mesen driver](../tests/mesen/sycamore_events.lua) · [Tests](../tests/test_sycamore_events.py)

Katarina’s ordinary opening has one active journal item about Baron Godwin. The existing English build also shows マクシムスを追う, an objective about pursuing Maximus. The extra entry is a data collision. The repair restores Japanese Rev 1’s selector bytes in place and preserves the genuine Maximus entry for the appropriate progress flag.

## Why this happened

C5:7B41 scans 41 three-byte conditions from FD:FD46 through FD:FDC0. The first byte selects a packed progress nibble at 7E:F46A. The second encodes inclusive lower and upper bounds. If the value is in range, the third byte selects a 26-byte text record at FD:4C40. The menu also retains the difference from the upper bound.

The first 37 records contain 36 distinct labels. The remaining four records are FF bytes in the original game. The English build used the beginning of this FF run for graphics. On the compressed Skills build these twelve bytes are now the start of a 14-byte mask.

| Offset | Changed triplet | Effect under the original selector |
| --- | --- | --- |
| FD:FDB5 | 00 00 00 | A zero value for flag 00 can add the Godwin entry. |
| FD:FDB8 | EF 0D 0D | Values 0 through D for EF add Maximus. This happens on Katarina’s opening. |
| FD:FDBB | 8D ED 6D | The lower bound exceeds the upper bound. |
| FD:FDBE | 6D CF 0C | Values C through F for 6D can add a Muse entry. |

Katarina’s ordinary selector reads FD:FDBA at C5:7B9B and adds text slot 0D even with the actual Maximus flag CE unset. The original flag CE range is 1 through E. The ROM repair restores all four original conditions. The game still scans 41 records and applies the stock behavior even if flag FF ever equals F. There is no change to progress, menu code, input, scrolling or save layout.

## Relocation

FD:FFE5 moves back three bytes to FD:FFE2. It shares three leading zero bytes with the preceding column. FD:FDB5 moves to FD:FFF0–FFFD. Two 24-bit pointers at F8:FF68 and F9:E0AF change. These are the spell 172 help record at EB:F658 and skill 94 help record at EB:FF10, respectively. Both destinations remain in the original ROM bank. The last two bytes of the bank remain FF.

A selector redirection would also require a new source for 123 bytes and changes to the reader’s pointer. This local move keeps the reader and cycle counts for the original conditions intact. The builder rejects a changed tail, either unexpected reference, or differences in any of the 456 decoded records containing 1,304 unique column addresses. The patch changes only four data spans and checksums. The two affected lines still decode to the same pixel masks.

The original FD bank ends in FF from FD:FDB5 onward. The reader establishes that the first twelve bytes are active. The remaining tail has separate evidence. The C0–C7 opcode scan for long addressing in this interval found two byte patterns in nine-byte sample data. No FD:FFE2–FFFF reads occurred in any of these power-on and journal recordings. This evidence is limited to the inspected code and routes. These captures do not traverse every scene or exercise the two affected help lines in play.

## Numbers and label scope

The Events command is English. The heading and journal text in the tested menus are still Japanese. The 36 original text records have no exact match against the Steam strings using the current decoder. Some characters are unresolved and the Steam log titles describe related scenes in different wording. The current evidence supports a later editorial pass.

C5:7C40 asks for two positions at x cell 3. The first row is the current offset plus one. Six rows are numbered even when some text slots are empty. In the ordinary capture the list cannot scroll. The assisted capture selects one condition for each of the 18 real flag indices while the list is assembled and immediately restores the progress bytes. Pressing down twelve times shows rows 13 through 18 with genuine two-digit numbers. An extra press does not move the list, then up returns to rows 12 through 17. Maximus genuinely appears at row 11. The assistance establishes renderer capability, without claiming those objectives coexist in an ordinary playthrough. The original 16-pixel spacing is preserved here pending the English journal layout.

## Verification

The repair was tested on standard 4 MiB Juniper (`3614487c` to `dca88422`), the 8 MiB [profile trial](sycamore-profile.md) (`6ff6c7c1` to `c7b87bb2`), the initial joined Chestnut test (`15f0517c` to `f0f64a8d`) and the restored Chestnut test (`ba72fc30` to `435fca6b`). No release files are modified by these helpers.

Each comparison checks 1,331 ordinary and 2,011 assisted samples of the random cursor, position and wallet. Fourteen 1,280-byte snapshots preserve the whole sampled party, inventory and progress block across the ordinary repair. Every pixel on 27 settled journal screens agrees with the respective Japanese control. The entire ordinary VRAM image at 8520 changes only in the second row’s text and graphics. The field return at 9060 accepts two complete captured images whose only difference is a torch animation.

To recheck local recordings run `python3 -B -m unittest discover -s tests -p test_sycamore_events.py`. To record another independent comparison, choose a fresh directory and call

```python
from tools import sycamore_events as t
base = (t.r.ROOT / 'build/latest-build/RS3-English-Juniper.sfc').read_bytes()
root = t.ROOT / 'repeat'
t.replay(root, base)
print(t.verify(root, base, t.apply(base)))
t.gallery(root)
```

The Japanese controls can be recreated with `t.reference(new_directory)` and passed as `reference=new_directory` to both verification and gallery. For a combined test, `t.controls(image)` independently reverts the fixed profile and journal spans to recover both parent images. The joined replay verifier is `t.verify_joined(root, image)`.

## E01–03 · Next Equipment fields

The [independent unassisted trace](../work/sycamore-events/gear/trace.tsv) uses the [same Katarina route](../tests/mesen/sycamore_events_equipment.lua) on the fixed profile parent. It records 22 calls to the original two-place number formatter at C5:CBA8 and eight color adjustments at C5:D818.

| Screen | Native calls in C5 | Confirmed display |
| --- | --- | --- |
| [Equipped weapon](../work/sycamore-events/gear/second.png) | 67C1, 67D6, 6BC0 | Physical and magical totals 3 and 3. Greatsword attack 10. |
| [Compare armor](../work/sycamore-events/gear/picker.png) | 63D9, 6EBF, 6EE1, 68F6, 691A | Two counts of 1. Leather Armor defenses 9 and 4. Blue +6 and +1. |
| [Remove armor](../work/sycamore-events/gear/remove.png) | 68F6, 691A | Red −3 and −3. |
| [After confirming](../work/sycamore-events/gear/after.png) | 67C1, 67D6 | Both totals drop to zero. |

These writers use map 5400. The compact bag count path checks for 5800, so its coverage does not extend to the equipment picker. During armor comparison the game temporarily inserts the candidate, calculates both totals, discards that temporary display packet, constructs the signed deltas and restores the actual equipment. C5:68FF and 6923 color the numbers. C5:6946 and 6969 color the signs separately. A spacing patch must preserve the sign and the one-digit offset rule. The attack and armor detail readers also serve other screens. This trace changes no digits. Reproduce it with `equipment(folder, image)` and `verify_equipment(folder, image)` using the fixed profile parent.
