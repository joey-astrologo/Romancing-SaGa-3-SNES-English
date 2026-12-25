# Nutmeg verification

[Private gallery](../work/nutmeg/trial/index.html) · [Story tracker](../work/story-map/nutmeg/index.html) · [Results](../work/nutmeg/trial/results.json) · [Hardware checklist](hardware-nutmeg.md)

## Contents

Nutmeg combines [five Pidona clues](pidona-clue.md), [the quest at the inn](pidona-rooms.md), [Settings](cinnamon-menus.md) and [Headbutt and Impale](cinnamon-actions.md) over Cinnamon. The [builder](../tools/nutmeg.py) produces the same bytes in reverse order and tests restoring each change to a separate control. The combined SHA-256 is `29177d3b9a8d536f281cc149c95b8f63bf1a64194089a5bad0903467d98932a6`.

Ten Steam records in seven scripts bring the tracker to 359 records in 130 scripts. The two new unassisted recordings add 14 visited scripts, including three with English present. The tracker now has 131 visits to distinct scripts, 63 with English. Some include conditions that can skip their translated text. The assisted visit to the room upstairs is outside those counts. The selector check covers all 3,072 entries, 2,765 bank 53 markers and 391 bank 55 markers.

## Timing

In the [palace comparison](../work/nutmeg/trial/battle/wide/68671.png) each new title appears for 34 frames. All other pixels in the 6,684 battle frames agree. The matched Headbutt call returns six master clocks later on the same scanline. Impale returns at the same clock. The two rejection tests with deliberately mismatched actors add 256 and 422 clocks respectively. The subsequent reference action has no shift. The six forest routes compare 174,000 combat samples and 214,590 controller state samples. Scratch remains on the original path.

The spell matrix checks 125,830 brightness writes and the 42 distinct announcements. Compared with Cinnamon, Berserk and Ray of Hope each move 13 writes horizontally and Sunshine moves ten. All stay on their original blanking lines and differ by at most 16 master clocks. Nine extra recordings isolate the difference. The control without either action and the Headbutt-only trial reproduce Cinnamon. Both actions together reproduce every changed clock. The checks compare the full files for state, graphics, commands and saves. The revised timing digest applies only to this ROM.

The first three-member Formation test captured a callback after its frame 3,150 stop marker. The first Skills control did likewise after frame 3,360. Separate runs in `repeat` retain the same traces through each marker and matching memory snapshots. The checks pin both original tails and use the complete repeats for comparison. In Settings, 18 of 15,276 brightness writes move by up to 14 clocks within the same scanlines.

## Rechecking

Run `python3 -B -m tools.nutmeg_preview --stage` to rebuild from the private sources, check the local recordings, generate the gallery and compare or create the private hardware file. Use `PYTHONPATH=tests python3 -B -m unittest test_nutmeg test_pidona_rooms test_pidona_clue` for focused checks.

The lower Evil Ogre label, Scratch, the shop stat digits and the rest of the conversation at the locked door are separate studies. The ordinary 4 MiB files remain Juniper Events. Physical testing of Nutmeg is open.
