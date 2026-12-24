# The first two enemy targets

[Compare Ellen’s turn](../work/grove-preview.html#targets) · [Builder and checks](../tools/target_grove.py) · [Draw routine](../asm/target_grove.asm) · [Mesen recorder](../tests/mesen/target_grove.lua)

On Julian’s route, accept Khalid’s and Julian’s first attacks. At Ellen’s Hand Axe menu, move down to Tomahawk and confirm. The cursor starts on Lobo. Press Up to highlight Faye, then confirm again.

| SFC enemy slot | SNES address | Japanese | Remaster | Bold width | Native field |
| ---: | --- | --- | --- | ---: | ---: |
| 32 | FD:0B80 | 地狼 | Lobo | 26 px | 32 px |
| 240 | FD:1200 | フェイ | Faye | 26 px | 48 px |

The build checks the Japanese record against the local database and verifies both remaster strings. The original eight-byte records stay intact. At C2:44DB the new call runs the original FE:AADA draw first, then checks the bank, record, panel position and measured length. It replaces the left edge and two halves of the lettering in the staging buffer. The hook at EA:4B50 and 384 bytes of graphics at EA:4C00 use the same palette and Bold shapes as the command list. Other targets follow the existing renderer.

## What the comparison tests

The control cartridge keeps all of Grove except these two labels. The [paired trace](../work/grove3/targets/trial/targets.tsv) records eleven selections over two turns, including the short displays before Ellen moves the cursor. Each draw has three timing checks. The verifier checks both 1,024-byte buffers before and after each draw, along with the foreground and outline pixels of both English names. The test also checks the Tomahawk announcement, menu and help transfers.

Nine [combat samples](../work/grove3/targets/trial/trace.tsv) track the selected action, target, WP and HP. On the recorded route Ellen spends one WP, dropping from 10 to 9. Faye takes 81 damage and has 7 HP left. Other parties, enemy groups, targeting modes and physical hardware still need coverage.
