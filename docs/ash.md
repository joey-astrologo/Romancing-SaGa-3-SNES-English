# Ash · Loanne, camp dialogue and compact party numbers

[Comparison gallery](../work/ash/base/index.html) · [Emulator results](../work/ash/base/results.json) · [Private 8 MiB cartridge](../work/ash-hardware/RS3-Ash-ExHiROM.sfc) · [Builder](../tools/ash.py) · [Tests](../tests/test_ash.py)

Ash is a separate ExHiROM test with SHA-256 `5b6124b1efe134b500d01a51476518e237893cacf37fcdb16fba8bd63908170f`. The standard 4 MiB ROM and patch in latest-build remain [Juniper](preview-juniper.md). The inventory heading is provisional. No Ash hardware result has been recorded.

## What is in the cartridge

* [Khalid’s campaign](army-next.md) now covers both victories, including the Steam 62031 departure for Loanne. The English speech opens its waits one and five frames later. Both advances still occur at 50,554 and 50,909. The controller replay reaches idle at 50,997. All 49,130 field samples and all 18,347 full work RAM hashes across the two battles match the control. Other strategies and defeat remain untested.
* [Camp names](../work/ash/base/camp/index.html) have five blank columns after Guard, before the name in “of guarding”, and before “further north” and “I do not wish”. Six controller runs matched timing, input, party state, story flags and random cursor across 214,590 frames. The verifier checks 238 paired screenshots and 23 lookups per run. The [assisted trial](../work/ash/base/camp/widths/index.html) covers all 16 positions within a tile and four joins per name. Eight frames also match the controller runs. The [default lettering](../work/ash/base/lettering.html) is still wider than a typed Monika in two places.
* [Party list](../work/pine-party/roster/party/index.html) HP and LP use the existing digit shapes on ten-pixel centers. The original upload has two unused name cells on supported rows. The display uses these cells for the numbers while keeping them out of the name map. The original path remains for unrecognized names, unsupported actors and out-of-range HP. The earlier assisted legacy example deliberately includes Japanese. The save-slot check caught leftover numbers beside Katarina’s name. Limiting the preview to six cells on eligible rows fixed it.
* [Item recipients](item-target-join.md) use the same WP and MP labels as Equipment. The four paired Mesen runs check 10,564 state samples, 316 actor and inventory snapshots, 36 panels and 187 consecutive updates during group recovery. Relative to the isolated Pine comparison the two-member menu begins one frame earlier at 7,891 in both Ash builds. The paired runs agree on confirmation, cancel, consumption, recovery and field return.
* [Forest replays](forest-outcome.md) agree on the eight first fights and returns, inventories, rewards and inputs. Five runs agree to the end. In three, enemy movement changes after exiting the menu. Panacea leads to another battle within the observation window and Everfrost Crystal loads the next battle 416 frames earlier. The eight schedules cannot establish a frequency change. Retain the original randomization code and investigate lost inputs, changed first fights or systematic shifts in encounter frequency.

## Implementation boundaries

[Camp assembly](../asm/camp_spaces.asm) leaves the original script intact. Two copies in 42:84F7–8511 and 42:861F–863B supply the following words. The trace accepts only the twelve expected copied reads in order at depth zero in event 852. The code, index and sixteen alignments of each continuation occupy 55:0000–4FFF. A local copy of the edited-name renderer starts at 55:A26F. The default escort name at file offset 2F3A80 moves one pixel left. Shifting the following words affected troop timing. The request uses a one-pixel adjustment at 215D00 and the corresponding edited-name position.

[Party assembly](../asm/party_digits.asm) uses 5E:7000–7FFF for code, 5E:8000–9FFF for 128 LP combinations and 5F:0000–F9FF for 1,000 HP combinations. The builder checks the original mirror before writing. C5:DA2B prepares the upload. C5:D038 and C5:D06B handle the first map and updates. C5:7F91 controls the save preview. Earlier isolated and combined checks can be repeated with the first two commands below.

## Reproduction

Run from the project root with the private inputs, earlier fixtures and local emulator cores. Rechecking rebuilds the expected image and validates retained captures. Capture needs a new destination and runs the new candidate against the retained controls. The optional stage step checks the exact digest and refuses to replace an unrelated file.

```sh
python3 -B -m tools.party_digits --recheck work/inventory-party/roster
python3 -B -m tools.pine_party --recheck work/pine-party/roster
python3 -B -m tools.ash --recheck work/ash/base --stage
python3 -B -m tools.ash --capture work/ash/repeat
PYTHONPATH=.:tests python3 -B -m unittest test_ash test_item_target_join test_camp_spaces test_camp_widths test_forest_outcome
```

Three cores passed twelve cold boots, nine writes, 27 reloads, 171 save screen checks, six multi-file restarts and six name imports. Julian’s edited ABC appeared in combat at frame 10,460. The routing probes check 3,072 events and 473,605 cursor positions, including 1,286 markers in bank 53. These checks use controlled paths and fixtures.

For an optional FXPak Pro run use a separate save, check the name editor and gender screen on back-out, enter a custom name, inspect the party list and save preview, then power off and continue. Record the build name separately from the [Rowan result](hardware-rowan.md). Keep earlier saves backed up.

## Separate experiments

The [optional second Sitrep](../work/army-next/evidence/index.html), [eight battle item labels](../work/item-forest/index.html) and [spell commands](../work/combat-next/index.html) remain outside this digest. Earlier versions changed the army replay when combined. The [revised spell dispatch](../work/ash-spells/proof/index.html) is a follow-up. The three-pixel gap before the announcement exclamation mark was selected for Squall and applied to Water of Life.
