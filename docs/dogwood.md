# Dogwood · palace, gate and battle checks

[ROM](../work/dogwood-hardware/RS3-Dogwood-ExHiROM.sfc) · [Before and after](../work/dogwood/gate/index.html) · [Actions](../work/dogwood/gate/actions/index.html) · [Spells](../work/dogwood/gate/spells/index.html) · [Measurements](../work/dogwood/gate/results.json)

The private 8 MiB trial has SHA-256 `ab737b8036d33a8e206a87a1de3a90644c030bd69e06dfb83bc0f5e89afbb178`. Use a separate save. The physical power cycle on aligned Rowan remains the only console result. The standard [Juniper Events](preview-juniper-events.md) ROM and IPS use the earlier translation.

[The palace](../work/dogwood/joined/palace/index.html) · [The gate](../work/dogwood/gate/palace/index.html) · [Story tracker](../work/story-map/dogwood-gate/index.html) · [Encounter diagnostics](../work/dogwood/joined/exits/index.html)

## Story

Mikhail asks Katarina how she lost the Masquerade. Katarina refuses to explain. After leaving town she cannot immediately re-enter Loanne. The four palace records are 72914, 72805, 72809 and 72935. Steam 72807 has no English words. The gate refusal uses 50768. The sword reference still calls the game’s live item reader.

The game retains both automatic pauses of 130 and 66 frames and all four manual pauses. The two versions reach the next script after the interview together. The controller route from power-on includes 18,940 frames through the return to the world map. The 496 prompt begins waiting at frame 18,804. Taps through 18,806 have no effect. Both versions accept 18,807 and 18,850. The alternate 494 prompt for a recruited Katarina remains Japanese in this trial.

The earlier three assisted palace branches and two longer calls also use the same inputs. B6E is reached in the longer B60 and B61 recordings. The tracker excludes those artificial visits. It shows 282 distinct Steam records across 79 scripts. Forty scripts with English occur in our eight natural opening recordings. Each number describes this cartridge and these recordings only.

## Revisions and controls

| SHA-256 prefix | Study | Finding |
|---|---|---|
| 435fca6b | Chestnut | Reference for commands, character setup and forest outcomes |
| 8eed6e65 | Four palace lines | Reference with the earlier untranslated action panels |
| dd163f14 | Three new actions alone | Matches the Chestnut palace recordings |
| 04c3d7f7 | Palace and actions | A single word differs for one frame after victory in the Balm and Celestial Dust recordings |
| 71da7c38 | First timing correction | Restores all 240 tested menu exits for those two items. A third enemy still shows the Japanese Wind Dart. Monika’s long custom-name route changes after camp |
| a3c5e3d9 | Additional enemy and timing fix | Accepts the third Wind Dart actor and restores the previous duration for unrelated high addresses |
| a0839c6b | Gate and palace without the actions | Control for the action pictures |
| ab737b80 | Gate and palace with the corrections | Combined test image |

A horizontal clock shift inside vertical blank is recorded separately from a moved frame, scanline or brightness value. Conserve Strength and Wind Dart use the two verified source records. The replacement skips the first native glyph and copies the English graphics over the complete row. The probes check the final registers and the status of the video transfer. Rapid Volley still takes additional time within the turn. Faye’s lower attacker label can still be Japanese while the upper panel shows English Wind Dart.

## Why we kept the failed recordings

The first panel trial passed isolated command tests. Khalid’s route exposed a different outcome much later. Two subsequent corrections reached the palace but changed the end of a forest encounter or an unrelated roaming enemy. The [diagnostic](../tools/dogwood_forest.py) checks the first differing frame, the return to the field, party, progress, inventory, random state and the next contact. It keeps the original rejection in the test suite.

The exit schedule changes both B presses. Each recording follows the second press for up to 1,491 frames. An enemy that stays away through that window has no recorded contact time. Both versions receive the same test inputs and load their own verified checkpoint. The [integration tests](../tests/test_dogwood.py) also retain the distinction between a script ending and the next script actually running.

## Combined evidence

The final run includes 12 boots, nine writes, 27 reloads, six custom or legacy name imports and 1,832 bank 53 markers. It checked 19,700 army samples, 6,684 boss samples and all 54,517 forest frames across eight item routes. In 360 matched pairs of menu exits, 287 contacts occurred on the same frame and 73 runs reached the end without a contact. Both sides agree on every sample. The six camp routes include 238 pictures and 64 word joins.

The spell matrix includes 116 cases with 57 casts plus five additional casts in alternate slots. All 42 announcement names retain the ten-pixel rule. Of 125,830 brightness writes, 240 moved by up to 20 horizontal clocks within the same blanking scanline. All 140,260 sampled battle states agree. The action checks use the independent gate control and include the second and third enemy Wind Dart cases.

Run `python3 -B -m tools.dogwood_preview --stage` to rebuild and recheck with local recordings. The [test suite](../tests/test_dogwood_preview.py) runs with `python3 -B -m unittest discover -s tests -p 'test_dogwood_preview.py'`. Earlier failed studies remain controls. Keep the [companion scene](loanne-party.md) and [Equipment layouts](chestnut-equipment.md) separate from this trial.
