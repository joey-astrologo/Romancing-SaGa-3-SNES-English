# Save and Load digit trial

[Paired images and enlarged clocks](../work/laurel-time/index.html) · [Cartridge edits and checks](../tools/laurel_time.py) · [Slot routines](../asm/laurel_time.asm) · [Mesen controller route](../tests/mesen/laurel_time.lua)

This private test follows the [corrected menu selector](larch-levels.md) at `036e4f6debbaa8707c8cb2f05c20b2c6f667a54352281ac8888fd3221e012404`. The new image is `9abb3cb637aeb6a2b0d1076d920d0c454ebfca3c57012254084a04dce3eb24c8`. No save record, checksum logic, input routine or time counter changed.

## Spacing to review

The [Birch comparison](../work/birch-numbers.html) flagged Play Time, HP and LP. The trial uses ten pixels between successive digits, moves LP left by one cell to match the party menu, and retains the existing separator and single-digit minutes. For example the game writes `0:2`, with no leading zero on the minutes. Within each 32-pixel field, the hour positions start at offsets 8 and 18. A single minute digit starts at 2 to sit closer to the separator. Two minute digits start at 8 and 18, leaving six more pixels before the first digit. Compare the assisted `99:59` and `10:0` rows before choosing this treatment. The widest examples fit.

## How the display works

* Save entry at `C5:7F91` still checks the six-cell name width via `5E:7500`. Eligible names already have their short HP and LP masks in party tiles `FE–105`. Others keep the native layout. Load starts separately at `C5:8416`. Both queue 1,216 bytes of the existing compact digit set from `5D:B6C0` to video memory `2540–29FF` in byte offsets.
* The slot tile base at `C5:CE12` advances from `280` to `2A0`. Each saved file still has eight name cells. After the existing reader returns at `C5:CE36`, the trial uses the last two cells for points only if all 128 bytes are blank and HP is below 1,000. The first six cells remain intact. Native map colors still drive LP including red and blue. A full name or out-of-range HP keeps its native point display.
* Play Time calls at `C5:82B7/82CD` and `C5:CE66/CE82` reuse the guarded two-digit formatter. The colon remains under the game's control. The new code uses the checked mirror at `5D:F000–F13B`. The common graphics upload path, including `C5:F4AF`, is untouched.

## Evidence and limits

Snes9x used the controller to write all three files, decline and accept overwrite, then load each file and reach the hall prompt and options. A second run entered ABC on the keyboard, saved all three files and reloaded the third. Both versions produced identical 8 KiB save files and matching recorded state in all six comparisons. The checks cover 48 paired screenshots, including every digit pixel on the complete Save and Load panels. Reloading the first two slots changed only the last-selected index in each emulator's initial copy.

Two Mesen runs per image exercise ordinary play and a display stress case. The latter seeds the play clock at 11 hours 59 minutes 53 seconds and supplies three preview records immediately before the display reader. It does not edit the actor's HP or LP. Both pairs agree across 4,802 state samples, 2,044 selected routine entries and 836 video and party snapshots. The checks cover the complete compact masks, all three saved names, point colors, and tile maps outside the affected fields including the blinking separator. Animated poses and a blinking colon can land on adjacent screenshot frames. The screenshot test masks the sprite area and flashing dots while the video check keeps both separator rows exact. After exiting, all sampled video memory agrees again at frame 10,080.

On each route four Save entries end forced blank at line 245 instead of 237, within vertical blanking. The remaining 4,726 writes per run retain their frame, scanline and value, including the original late writes. This covers the tested Snes9x and Mesen routes. Other cores, eight-character legacy Japanese files, hardware and combined builds still need checks.

## Reproduce

Use a fresh directory for new recordings. To recheck the existing evidence, use `root=t.ROOT` and omit the replay line.

```sh
python3 -B - <<'PY'
from tools import laurel_time as t
base=t.CART.read_bytes()
image=t.apply(base)
root=t.ROOT/'repeat'
t.replay(root,base,image)
print(t.gallery(root,base,image))
PY
python3 -B -m unittest tests.test_laurel_time
```
