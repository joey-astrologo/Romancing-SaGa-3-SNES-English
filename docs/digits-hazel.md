# Equipment LP

[Hazel comparison](../work/hazel2/lp/index.html) · [Previous HP work](digits-alder.md)

The two LP values on the right share Alder’s high-resolution HP numeral shapes. Their centers stay 10 pixels apart within each number. The current value sits closer to the slash on the left and the maximum sits closer on the right. The slash keeps its original tile. The left party list, defenses, Tech, Spell and lower stats keep their previous spacing.

On a 512 × 448 screen the two current digit masks start at X 410 and 420. The two maximum masks start at X 450 and 460. Each mask is eight pixels wide, with the original glyph centered inside it. The two fields occupy X 400–431 and 448–479 on rows 94–125. A one-digit reading suppresses the tens glyph and keeps the units position. The numbers use fixed spacing even for a narrow 1.

## What the captures establish

In the [ordinary trial](../work/hazel2/lp/trial/13500.png), Julian, Ellen, Sarah, Thomas, Khalid and Monika all have 10/10 LP. The controller sequence enters Equipment, switches down through the entire party, wraps to Julian and closes the panel. It starts from reset and follows the opening past the forest battle.

The second sequence writes display-test values into the six party records at frame 13430 on both cartridges. Only [this assisted script](../tests/mesen/digits_hazel_assisted.lua) changes those values. It covers the exact quarter threshold, both warning colors, hidden tens, two broad digits and a return from one digit to two.

| Member | Frame | Assisted LP | Current color |
| --- | ---: | ---: | --- |
| Julian | 13500 | 0/10 | Red |
| Ellen | 13590 | 3/12 | Red |
| Sarah | 13680 | 4/12 | Blue |
| Thomas | 13770 | 5/12 | Blue |
| Khalid | 13860 | 89/99 | Blue |
| Monika | 13950 | 7/7 | Black |
| Julian again | 14040 | 0/10 | Red |

The checks compare the two settled LP masks, their palettes, uncovered background, slash, neighboring text, all 1,024 party bytes including play time and the event trace. Walking portraits can be in different poses. Their animation rectangles are excluded from the settled screenshot comparison. During switches the verifier checks 17 consecutive frames per member. Each screenshot must show complete adjacent HP and LP readings in order. Mesen can deliver a screenshot later than the actual upload, so the timing assertion uses VRAM. The overlay installs the compact masks at input +9 on first entry. During the six direct switches the previous masks remain through input +2 and the new masks appear at +3. The initial native draw before the English overlay remains visible in the VRAM trace.

A separate replay checks the same compact numbers on the older full redraw path. That path waits through two more frames per switch. The verifier requires exactly that difference on the play clock and identical party data everywhere else. Comparing the two normal direct paths, Alder and Hazel, allows no clock difference.

## Cartridge changes

The [builder](../tools/digits_hazel.py) uses five guarded spans already owned by the equipment renderer. Its only additional storage is a 40-byte number packet.

| Address | Role |
| --- | --- |
| C5:2E45 | Commits the map queue after the original initial upload wait |
| E3:F460 | Redirects only the equipment branch of the shared actor renderer |
| FD:7290 | Keeps the eleven original confirmation cells and packs twenty additional cells |
| FD:7670 | Reuses 224 bytes at the end of the old label storage for the HP and LP routine |
| FD:7750 | Remaps all 38 visible label cells, including repeated blanks and the shared start of Mag DEF and Magic |
| FD:9CB0 | Starts label expansion after the LP masks and appends to the number queue |
| FD:9DC8 | Stores the 40-byte HP and LP map packet after a reserved FF byte |

The [routine](../asm/digits_hazel.asm) reads actor bytes 18 and 19, masks off bit 7 and clamps values beyond 99 before looking up digit masks. It passes the original bytes to the game's palette routine at C5:D688. Static label packing frees four 16 × 16 cells for current and maximum LP at WRAM 2DA8–2EA7. The full initial transfer remains 3,072 bytes. A direct redraw now transfers 896 bytes instead of 640. The creation profile still uses its original numeric call and the existing delay values.

An early trial exposed the number queue before the initial wait. The interrupt consumed the first packet and the stat labels never appeared. The retained version stages the queue with FF at 3FDE until the initial wait or direct draw completes. It then publishes the D3 first byte. The initial map transfer ends at FB bytes. The direct path continues with the Tech number after 37 bytes. The tests inspect layout read order, complete overlay buffers, label masks, neighboring HP tiles and the return to the main menu.

The first integrated candidate broke the confirmation screen because [the profile reader](../asm/creation_stats.asm) copies the first eleven cells directly from FD:7290. The field-only call guard did not protect this shared source. The corrected version retains all 352 original bytes at the same address. The [profile check](../tools/profile_guard.py) compares the repaired image with Alder across all eight protagonists, both decline screens and three frames of a wide custom name. All 13 comparisons passed. This also catches errors common to both sides of a comparison that changes only the roster ages.

The reset-only [CPU exercise](../tests/mesen/digits_hazel_range.lua) cycles X from 0 to 255 with current byte X, maximum byte 255−X and HP equal to X. Both LP slots see every possible raw byte, including the high bit and out-of-range values. It checks all 98,304 bytes of the three masks, both sides of their buffers, the stack, X, Y and a scratch word. These 256 pairs cover each input byte in each slot. The playable cartridge does not contain the test reset vector.

## Reproduction

Run `python3 -B -m unittest discover -s tests -p test_digits_hazel.py` for offline checks. The isolated 4 MiB image has SHA-256 `a23ce212b339e7205147c624ccfec645336e47f757d208d6cced8a78e376e309`.

```python
from tools import alder_build, digits_hazel as lp, regression as r

parent = alder_build.build()
base = parent[1]
image = lp.apply(base)
root = r.WORK / "digits-hazel-new"
lp.replay(root, base, image)
print(lp.verify(root, base, image))
print(lp.range_test(root / "range", image))
lp.gallery(root, root / "index.html")
```

For the integrated comparison, use `lp.control(parent, trial)` as the baseline. It restores only the five LP replacements and number packet and checks that reapplication produces the combined image. The Hazel candidate `7f851916` uses control `34810d83`. For the older full redraw comparison, use `lp.Switch.replay` and `lp.Switch.verify` with the same candidate and only C5:3C76 restored to the full redraw call.
