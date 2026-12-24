# Blind, Confuse and the two Miss paths

[Compare the six frames](../work/popup-status.html) · [Battle checklist](battle-graphics.md) · [Earlier MISS and STUN trial](popup-english.md)

Run `python3 -m tools.popup_status` with Japanese Rev 1, Mesen and Pillow. The [checker](../tools/popup_status.py) makes a private [checkpoint](../tests/mesen/popup_checkpoint.lua) at tick 12400 of the normal opening replay. It resumes that battle in four independent Mesen processes with private SRAM and temporary cartridges. The [observer](../tests/mesen/popup_status.lua) records every skill substitution, chance override and display flag read. The checkpoint is local to the run. Use `python3 -m tools.popup_status --recheck work/popup-status-ROW` for an offline comparison and `python3 -m unittest discover -s tests -p 'test_popup*.py'` for [focused checks](../tests/test_popup_status.py).

## Eye Gouge confirms the Blind popup

At tick 12773 the test changes the queued basic attack at WRAM `1545` from `01` to Eye Gouge `97`. Actor and target `81` stay as selected. The SFC skill matches remaster skill 152. The game handles damage, chance, status and display. The Japanese cartridge remains byte-identical to the source.

At tick 12821 the combat code reaches `C2:C6AD`, calls `C2:A061` with mask `80` and writes `80` to target status byte `7E:2086`. The output flags are `21`. The damage pass emits 29. On tick 12949 the `20` test dispatches to `C1:B96D`, which passes `0E,0F,17` to `C1:B9EE`. These values select **ダーク**. All three visible glyphs are present in the enlarged video capture. The earlier 4 KiB sample ended before the third glyph.

| Source offset | Layout byte | ID | OAM tile | Visible VRAM | Japanese | English trial |
|---|---|---|---|---|---|---|
| 22FA26 | E8:CA3A | 1E | 6C | 8DA0 | ダ | BL |
| 22FA40 | E8:CA3E | 1F | 6E | 8DE0 | ー | IN |
| 22F773 | E8:CA5E | 27 | 8E | 91E0 | ク | D |

The separate trial builder starts with the earlier MISS and STUN prototype and changes only these three records plus the checksum. Each retains its own compressed size of 26, 19 and 26 bytes respectively. The third tile loads one tick after the first two. The word bounces over the fairy on OAM ticks 12959–12989, settling at glyph origins (84,200), (92,200) and (100,200).

## What appeared for confusion

A separate test queues Id Break `84` (remaster 133). For its confusion check only, the observer substitutes `00` for threshold `1D` at the comparison in `C2:C74D`. The unmodified threshold did not produce confusion in this encounter. The successful path reaches `C2:C6B5`, passes `03` to `C2:A061` and writes level `01` to `7E:2086`. Display flags remain `01`. The only feedback in this action's popup sequence is **49 damage** on ticks 13030–13060. Other confusion levels, attacks without damage, portraits and subsequent turns remain open.

## What remains unknown for Evade

The native opening miss uses flag `80`. In a fourth test, only the six display reads of `7E:0F28` receive `40` in place of `80`. The first test dispatches one tick earlier. Both paths call `C1:B8FC` with the same pair of glyphs `0A,0B` and render ミス for 31 ticks. This confirms a shared display path. A naturally successful evasion, including a learned evasion, is still needed to connect a gameplay event to that flag. No independent Evade or Confuse artwork was introduced.

## Validation and limits

Two independent sets of four runs agreed across all 462 hardware snapshots, each containing OAM, palette RAM and 8 KiB of video RAM from byte offset `8000`. The Japanese and English Eye Gouge traces matched exactly, including the preceding Miss and 29 damage. Across 122 paired snapshots, only the eight intended artwork tiles could change, and only during their measured load intervals. The checker also compares visible pixels with composed hardware poses, allowing Mesen's one-to-three-tick screenshot delay.

These are controlled skill tests in one fight. They do not prove that the party normally has the substituted skills here or that these tiles are exclusive to these labels elsewhere. Check bright backgrounds, status persistence, alternate targets and additional encounters before integrating artwork into a playable build.
