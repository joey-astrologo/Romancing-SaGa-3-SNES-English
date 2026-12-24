# Rowan · Ellen, Sarah and Monika leave camp

[Compare all eleven screenshot pairs](../work/camp-rowan-review.html) · [Branch survey and original lines](camp-branches.md) · [Builder and verifier](../tools/camp_rowan.py) · [Name reader](../asm/camp_rowan.asm) · [Tests](../tests/test_camp_rowan.py)

Six more Steam messages are playable across three endings of the supply scene. [Hazel](camp-hazel.md) supplied the Thomas continuation and [Alder](camp-alder.md) covered Julian. The three scripts here use the same call from 852 into 853. The stock branch tests determine the destination.

## Reading the screenshots

The new exchanges use **assisted Mesen captures**. The [fixture](../tests/mesen/camp_rowan.lua) enters 852 in Katarina’s room. It changes one flag nibble immediately before the chosen test in 853, restores the byte on selection and leaves the grant commands and movement intact. The background, characters on screen and bubble positions reflect the room. Walking these three routes on their own maps remains open.

| Event | Steam line | English rows with default names | Name source |
| --- | ---: | --- | --- |
| Ellen 855 | 61373 | Oh, great. Serves us<br>right for meddling. | |
| | 61383 | Come on,<br>Sarah. | NPC 02 |
| Sarah 856 | 61412 | This chance meeting<br>changed my life for good!<br><br>I'll show Sis that<br>I can stand on my own! | |
| | 61425 | Let's go,<br>Sarah! | Player 02 |
| | 61436 | Okay, Sis! | |
| Monika 857 | 61458 | I pray fortune smiles<br>on you in battle,<br>Brother. | Address FC |

The opening joke condenses the remaster's line about sticking their noses where they do not belong. Ellen drops the sigh to make room for the live name. Sarah keeps the chance encounter and the wish to show her sister she can stand on her own. Her second screen scrolls the first row off and keeps “changed my life for good!” at the top. Monika uses “I pray” to fit the original number of commands before the name.

## Names and spacing

All three `4A` calls still run. Ellen reads the NPC slot. In Sarah's tests only, the fixture supplies player 02 and eight bytes at 7E:F300 for the lookup, then restores player 07 and her name on return. Monika addresses her brother using the fixed title from slot FC. The verifier checks the actual bytes in 7E:D56D, each draw callback, the second saved cursor, the return and restoration.

The exact default Sarah bytes use two live draws and a third block containing the punctuation. The second draw advances the nested return over `4E 02`. Edited names execute that skip instead, preserving the dispatch count. Latin edits add the exclamation point in the keyboard renderer. Native edits retain their glyphs and omit the exclamation point. Tests include a two-byte native edit and an eight-byte native edit beginning with the default name. Both exercise the original renderer.

The verifier compares the visible pixels on the name row with the Bold font and measures each gap, including the one before punctuation. All five English examples begin at x = 97 and have a single blank pixel between glyphs. The measured ink spans for Sarah., Sarah!, Luna!, WWWWWWWW! and Brother. are 32, 32, 27, 74 and 43 pixels. The widest example leaves 69 blank columns at the right edge of the 144-pixel row.

## Timing and coverage

| Default | Branch frame | Live lookup | Input waits begin | Return to 852 | New marker hits |
| --- | ---: | ---: | --- | ---: | ---: |
| 855 | 14228 | 14395 | 14255, 14400 | 14569 | 18 |
| 856 | 14229 | 14575 | 14260, 14400, 14580 | 14757 | 38 |
| 857 | 14226 | 14322 | 14328 | 14387 | 13 |

These frames match the Hazel controls. The combined Rowan image `8f3339f3…` passed seven pairs through frame 16500, covering 7,132 interpreter records, 221 standard window dumps and five timed replies. The call trace checks the saved 852 cursor ED:6A83 and limit 6A92 through the branches. Grant histories and all 29 preceding window tile dumps match for each pair. Edited Sarah names skip one marker. The last wait begins at 14580 for two bytes, 14582 for Luna and 14586 for both eight-byte edits on both cartridges.

The 133-pixel second row of 61412 uses all nine blocks and already advances the cursor. A redundant line break in the first draft caused an extra scroll. Rowan substitutes one skip for the break at FC:2AFC. The single remaining scroll starts two commands earlier in English. The two corresponding dispatches at FC:2B04 and FC:2B05 run at 14392 and 14393, two frames later than the originals. Every other dispatch retains the control's frame, including the next wait at 14400.

The seven-cell moving reply has no input wait. The engine starts movement at 14755 and returns at 14757. The verifier checks VRAM at return and checks the actual visible text separately. The arrow occupies the final cell. During fast emulation the screenshot buffer sometimes showed only “Ok” at return even with complete VRAM. The recorder now takes its PNG at 14767, twelve frames after movement begins.

Six separate Snes9x controller replays cover Mikhail, Khalid and four Julian input schedules. They compare 115,620 field samples and 231 PNGs exactly against Hazel. They guard earlier gameplay and do not visit these three branches.

## Cartridge layout

| Use | CPU interval, end excluded | Bytes |
| --- | --- | ---: |
| Nested name and keyboard code | EF:86BC–87F8 | 316 |
| 855 | EF:899E–8A2E | 144 |
| 856 | EF:8A2E–8B21 | 243 |
| 857 | EF:8B21–8B8F | 110 |
| Three final masks | EF:8E00–8E60 | 96 |

The three copies leave 177 bytes before the reader at EF:8C40 in the isolated dialogue build. The [integrated cartridge](../tools/rowan_tables.py) reuses 113 bytes for three unrelated strips, leaving 64 bytes at EF:8B8F–8BCE. The original FC scripts and the previous 53 script copies stay intact. The 392-byte directory now has 56 entries covering 130 passages. CPU probes check all 3,072 directory resolutions and 1,773 marked cursor positions, including 192 in the overflow map. A direct call lacks the nested name context, so the final Sarah punctuation markers require the real 852 → 853 call in the room fixture.

### Relocating the Julian reader

The integrated build also [moves Alder’s name renderer](../tools/rowan_alder.py). The six earlier allocations lay within compressed battle graphics at E3, in streams B1, B2, DB and E0 indexed at E2:8000. Repeated FF bytes there form part of the artwork. The relocation restores the original bytes and packs all 375 bytes of code and masks at ED:5C00–5D76 inclusive.

Rowan’s name reader now jumps to ED:5C00 when it encounters 854. The keyboard path at C6:A311 jumps to ED:5C76. The code loads the three 64-byte Julian masks starting at ED:5CB7 and still calls Hazel’s punctuation reader at EF:8D30 when the Julian test misses. On the experimental 8 MiB image the return to Monika moves from ED:CEBE to 45:0049. The caller entry points and graphics stay fixed. Tests cover both destinations, the source ranges and the jump operands.

The [expanded branch recordings](../work/rowan4/expanded/branches/) on image `885321eb…` passed a second comparison against the combined 4 MiB image. All seven runs match across the 221 window dumps and five timed replies. The comparison accounts for the relocated 852 and 853 addresses. The live name rows and short reply also pass the screen checks.

### Checking the storage before relocation

An [additional watch](../tools/rowan_watch.py) covers ED:5B8B–5FBE, EF:8B8F–8C3F and E1:7F65–7FFF inclusive on the original Hazel image. All 1,408 bytes matched the Japanese image and contained FF. Mesen observed no reads or instruction fetches there during [room 4C0](../work/rowan4/extra-watch/watch4C0/access.tsv) or [Julian’s forest battle](../work/rowan4/extra-watch/forest/access.tsv). The 592 room and 1,361 forest control reads include startup, FC:F279 in the room, the Garuda sprites and FE:39AD during battle. The verifier checks the complete access order, the selected ranges, the image hash and independent route digests. This evidence covers only the two tested routes. [Offline tests](../tests/test_rowan_watch.py) reject missing controls and accesses at either edge of each watched region.

## Reproduce

The standalone trial uses Hazel `7f851916…` and produces `e974b48a…`. This comparison isolates the new dialogue before the Julian reader relocation. Run the first command for the offline checks. The second command rechecks the [saved captures](../work/camp-rowan/e974b48a/rowan.json) and regenerates the gallery from them. The last records new emulator runs in a fresh folder.

```sh
python3 -B -m unittest discover -s tests -p test_camp_rowan.py
python3 -B -m tools.camp_rowan --recheck work/camp-rowan/e974b48a
python3 -B -m tools.camp_rowan
```

For the combined image, rebuild both cartridges in memory and run the same checks against the [integrated recordings](../work/rowan4/camp/rowan.json). This also restores the screenshot gallery to the integrated version.

```sh
python3 -B - <<'PY'
from tools import camp_rowan as camp, hazel_build, rowan_build
parent = hazel_build.build()
trial = rowan_build.build(parent)
root = camp.r.WORK / "rowan4" / "camp"
print(camp.verify(root, parent, trial))
camp.gallery(root)
PY
```
