# The goblin report and Khalid’s offer · Steam events 859 and 85A

[Original-map gallery](../work/camp-elm/index.html) · [Cheer placement](../work/camp-elm/cheer.html) · [Current replays](../work/camp-elm/fa34f352/results.json) · [Earlier baseline](../work/camp-elm/1ebd9377/results.json) · [Tests](../tests/test_camp_elm.py)

This private 8 MiB experiment takes the combined Juniper cartridge at `cb569a30…` and produces `fa34f3528e302201abadac810ba547b50ea4c103c4af06e1bf2c8b651ed32798`. The [compiler](../tools/camp_elm.py) reads the 18 paired messages at Steam lines 61700 through 61905, verifies their source digest and resolves the English name tokens against the same archive. It adds 15 English passages and reflows the three already translated lines 61709, 61751 and 61876. All words, punctuation and 29 Steam pauses survive, including the em dash in 61819. The existing Bold glyph draws that dash eight pixels wide with a nine-pixel advance.

## Layout and live names

- The shared report in 85A has 11 speeches and 21 pauses. Steam names Godwin four times, Baron once and Loanne once. The event follows those English references, including places where Japanese also uses a title. Line 61905 omits the place in English.
- The 859 continuation adds seven speeches and eight pauses for Khalid. His first line uses the final window of the preceding report. In 61715, Monika is a live NPC. The reference to Loanne is literal in the Steam string. Neither tested character can rename Monika on these routes.
- The soldiers’ “Hurrah!” spans x = 109–146 in the trial, centered at 127.5 across the four speakers. The project owner selected this centered version. The alternate left alignment spans x = 57–94. The wording and input frame are identical. The Japanese comparison uses the original cheer from the parent cartridge. `build(parent, center=False)` reproduces the left alignment.

## Controller evidence

The 50 full Snes9x frames were checked against the expected text pixels, including rows retained during scrolling. All earlier event, cursor, position and movement samples match the corresponding controller baseline. Mikhail enters 85A directly from 858. Khalid reaches 859 first and calls 85A. The two actors return to the same idle states on map 262 after seven additional pauses, 210 frames later under the fixed 30-frame button schedule.

| Controller | First event and frame | Field samples | Verified screens | Marked blocks | Idle from |
|---|---|---:|---:|---:|---:|
| Mikhail | 85A at 9197 | 5,700 | 21 | 322 | 10592 |
| Khalid | 859 at 26077 | 23,300 | 29 | 472 | 27768 |

The current Khalid controller suppresses input from 4410 through 4469, then follows the standard walk. The earlier combined parent at `c13edf69…` instead required starting the forest walk 60 frames early. The same patch on that parent produced `1ebd9377…`, passed all 50 screen comparisons and reached the same exits. The two replay schedules are kept separate.

## Inventory failure checks

Three assisted Mesen replays use Katarina’s room and redirect interaction 406 to 859. The fifth and sixth variants modify only the bag immediately before the specified grant. The checks compare the trace, stack, marked draws and every tile pattern in 71 window captures through the first completion of each exchange. The fixture can restart after that completion.

| Route | Transfer frame | Depth | Saved return | Verified windows | End |
|---|---:|---:|---|---:|---:|
| Normal call | 7993 | 1 | 42:101B | 29 | 13407 |
| Fifth grant at 99 | 7887 | 0 | Previous 42:1007 retained | 21 | 11866 |
| Sixth grant with a full bag | 7888 | 0 | Previous 42:1007 retained | 21 | 11866 |

Only the normal call restores the return to 859, at frame 11861. It keeps the selected event number 85A. A failed grant jumps directly to 85A and ends there. This distinction exposed a name bug in an intermediate trial. All six named windows still displayed Japanese names on either failed grant despite passing the controller checks. The [revised reader](../asm/camp_elm.asm) now handles both stack depths. It also preserves the early branch for events below 852, removing a one-frame discrepancy at 7567 in the forest introduction that had delayed later combat.

## Storage and reproduction

The guarded scripts occupy 42:1000–1322 and 42:2000–265B. Their 150 and 322 active glyph markers share the existing bank 42 bitmap. The grant opcodes and their operands remain in their original order. The 303-byte name reader at 45:4000 uses 1,856 bytes of masks from 45:4200. Its two hooks occupy 45:3006–300F and 45:1163–1168. Earlier compiled events and published files are untouched.

Run `python3 -B -m unittest tests.test_camp_elm` for the offline checks. The following verifies the saved evidence. For a fresh recording, use a new folder, run `c.capture(root, parent, image)` and then `c.capture_transfers(root, image)` first.

```python
from tools import camp_elm as c, juniper_tavern, rowan_build

parent = juniper_tavern.expanded(rowan_build.build())
image = c.build(parent)
root = c.r.WORK / "camp-elm" / c.r.sha(image)[:8]
report = c.verify(root, parent, image)
page = c.gallery(root, report)
```
