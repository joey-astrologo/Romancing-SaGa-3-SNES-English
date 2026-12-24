# From the opening to the war camp

[Compare the screens](../work/field-dialogue-review.html) · [Controller replay](../tools/field_dialogue.py) · [Tests](../tests/test_field_dialogue.py)

Nine Snes9x runs start from power-on with blank FF save RAM. They use the pilot, expanded preview and the [menus preview](preview-menus.md). The driver selects the protagonist, accepts the default name and uses the D-pad and A. There are no save states, event redirects, quest flags or forced battle results in these runs.

Julian starts walking at frame 9,336 and Khalid at 7,942. The same 20 D-pad holds avoid wandering enemies on map `250` and trigger `84E` at pixel (712, 39). Repeated A presses win the Garuda battle. Mikhail reaches the camp through his own opening.

| Route | Forest exit | Post-battle event B42 | Camp event 852 | Steam lines seen in camp |
|---|---:|---:|---:|---|
| Mikhail | — | — | 6,060 | 61063, 61089, 61876 |
| Julian | 10,953 | 24,944 | 25,393 | 61063, 61089, 61192 |
| Khalid | 9,559 | 22,693 | 23,143 | 61063, 61089, 61876, 61709, 61751 |

All eleven visits matched the expected speech cursor, actor, map and full Bold text at its expected position. On map `24E`, lines 61876 and 61751 fit at (48, 31) and (16, 79). This confirms both previously clipped room captures through normal play. For the final two Khalid lines, the game still reports event `85A` after returning to script `859`. The checker uses the restored script limit and cursor to identify the speech.

## Timing and scope

The expanded preview (`a0c31d71…`) and the menus preview (`36aea6ed…`) matched all 23 PNG files, the sampled work RAM reports and 48,720 frame records. Each record tracks the event, map, position, cursor, script limit and active flag from frame 5,500 through the frame preceding the final screenshot. The gallery shows each distinct line once. These routes do not exercise shop purchases.

Compared with the pilot, all twelve screenshots outside those speeches matched. Julian has a timing difference after his last translated reply. All three cartridges select untranslated event `854` at 26,997. After a live name, the script cursor reaches `FC:2A40` on frame 27,088 on the pilot and 27,087 on the expanded and menu images. With A every 30 frames, it advances at 27,121 on the pilot and 27,091 on the other two. Map `253` appears 30 frames earlier and event `B3E` starts 31 frames earlier. The checker pins that difference. All three show identical pixels by frame 27,800. A [follow-up test](camp-trial.md#normal-play) isolated a one-frame difference at the end of the live-name buffer. A slightly later A press restored matching arrival frames.

During route exploration, taking an optional fight on an earlier Khalid path led to different subsequent enemy contacts between pilot and expanded. The checked routes avoid those fights. Their results cannot establish identical random encounters, other protagonist branches, or behavior on other cores. Line 61288 and the Faros door still need controller-only routes. The [Faros map fixture](map-windows.md) uses a supplied entrance and story flags.

## Next candidate

Steam line 61099 in `852` ends with an input pause and `4F40` (clear). The batch compiler requires a close at this boundary. An offline assembly test fits the Steam text into three rows of 214, 201 and 131 pixels within the 224-pixel window. It uses 37 drawing and newline steps plus one timing skip, retaining the 38 Japanese dispatches. The extra 131 bytes fit within the current bank's 166 unused bytes. The [separate camp trial](camp-trial.md) relocates the following scripts, rebuilds the marker table and checks both sides of the clear. The Menus image used on this page still has the original Japanese line.

## Reproduce

With the project database and Snes9x libretro core installed, run the commands below from the project root. The second command writes a fresh run directory under `work/` and updates the gallery. Use `--recheck` with a saved directory to repeat verification without launching Snes9x.

```sh
python3 -m unittest tests.test_field_dialogue
python3 -m tools.field_dialogue
python3 -m tools.field_dialogue --recheck work/field-dialogue-2
```
