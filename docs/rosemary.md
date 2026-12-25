# Rosemary verification

[Comparisons](../work/rosemary/campaign/index.html) · [Story tracker](../work/story-map/rosemary/index.html) · [Results](../work/rosemary/campaign/results.json) · [Console checklist](hardware-rosemary.md)

The private 8 MiB trial has SHA-256 `49e1a595ab7c83012e7c5f80b26a546bbc149e0a49e70f588594f481fd276643`. Rebuilding the three changes in different orders gives the same cartridge. The 4 MiB Juniper Events ROM and IPS remain separate.

## Army menus

[All 45 commands](../work/rosemary/army-joined/orders/index.html) fit their existing six cells. The counter and cursor use their original positions. Six commands appear during the ordinary opening. The other 39 are assisted display checks that replace only the six menu IDs at $7F:6F17 in a checkpoint. We did not select or unlock those tactics. The two Front Guard commands and the extra Trebuchet Unit label are in the [editing log](editorial.md).

The [formation comparison](../work/rosemary/army-joined/formation/index.html) covers both opening battles. The prompt uses Steam battle entry 58. Column and Echo Ctr come from entries 1 and 7. Both replays choose Column. The 14-pixel victory field shares its names with the 16-pixel list. Checking $03ED keeps the two new strategy announcements in their original Japanese until the narrower text is ready.

The [army checks](../tools/rosemary_army_checks.py) compare 49,130 field rows, 19,700 battle samples, the graphics buffers and each of 20 regular pictures. All 6,712 battle differences fall in the menu intervals. A second replay with extra captures matches the guarded diagnostic on all 27 pictures, including both victory announcements. The palace and reunion recordings reproduce the same battle prefix.

## Loanne and the forest

[Gate conversations](../work/rosemary/gates/index.html) cover 24 paired cases. Only the speaker commands move to English. The original event directory stays unchanged. The 494 choice still moves the player inside or back to the map. The 43D reply clears at tick 19,026. The normal Katarina walk sees neither passage. Temporary flags exercise both lines and the 16 role values. The gallery identifies these cases. See [source matching](parsley-dialogue.md).

The story tracker counts 457 different Steam entries in 150 scripts. Of the 154 scripts visited on eight recorded routes, 87 contain some English. A visited script can have English on a separate branch.

[Monika’s two titles](../work/rosemary/battle/index.html) account for 68 changed frames in 84,903 video pairs. The 415 memory differences in the bedroom replay agree with the independent battle recordings. Knee Split prepares a scroll value one frame earlier without any earlier visible change. All 119 extra pictures using the widest name match Parsley.

For Thomas’s older Squall test, the same ROM produced 32 differing screenshots among 65 repeat captures. All three logs, 39 binary files and initial SRAM matched Parsley exactly. Every still matched a previous capture at that numbered frame. The command and announcement require the Parsley pictures exactly. These older captures cannot establish video timing by themselves. The separate checks for 42 spells still compare writes and margins.

## Reproduction

Run `python3 -B -m tools.rosemary_preview --stage` with the private recordings. To create new recordings in fresh destinations, run `python3 -B -m tools.rosemary`, then `python3 -B -m tools.rosemary_army_checks` and the extra Squall recording below. The army tests require the original local Parsley checkpoint and previous trial evidence. Use `python3 -B -m tools.juniper_journal --preview` for the standard pair.

```sh
python3 -B -c "from tools import rosemary as z, combat_art as m; m.capture(z.ROOT/'squall-replay', z.read())"
```
