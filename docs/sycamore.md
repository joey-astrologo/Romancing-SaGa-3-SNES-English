# Sycamore · private 8 MiB trial

[Before and after](../work/sycamore/guard/index.html) · [ROM](../work/sycamore-hardware/RS3-Sycamore-ExHiROM.sfc) · [Results](../work/sycamore/guard/results.json) · [Opening tracker](../work/story-map/sycamore/index.html) · [Tests](../tests/test_sycamore.py)

SHA-256 `5b5ee6d33ad9968c3b80b0f3924932252f1a923c6c08ded66ac8d5d37ab681e7`. Use a separate save. The [Juniper ROM and IPS](preview-juniper.md) remain the 4 MiB playtest files. The owner’s FXPak Pro report covers the earlier aligned Rowan revision.

## What to try

* Follow Khalid through the throne fight. Mikhail’s [address](throne-return.md) now lines up “and Sarah.” with the other names, including edited names. Monika then [thanks Khalid and Thomas](throne-follow.md). The ten new Steam records bring the tracked total from 244 to 254. Thomas’s reply already existed and counts once. This revision uses the original automatic timers. The approved longer timers and Julian’s replies are in the following trial.
* Open Save, then restart and check Continue. [Two-digit minutes](laurel-clock.md) use the same 10-pixel spacing on both lists. The game still blinks the separator. The recorded slots include a real 0:02 save. The 10:00 and 99:59 samples are assisted.
* Switch characters in Skills and Spells. The [revised selector](hawthorn-selector.md) preserves the compact numbers. This cartridge has the same 36 first-position battle spell commands as Hawthorn.

## What the comparisons caught

The first combination changed the state of Sarah’s route with Luna. Limiting the prefix work to bank 55 restored that route but left a difference in Monika’s eight-W run and brief differences for Ellen. The final dispatch handles new punctuation only at the first expansion depth in bank 55. It restores the existing depth-two path elsewhere. The two earlier cartridges are negative controls. All six keyboard replays now match Hawthorn’s state, controller and final screen evidence. The checks include 238 screens, 64 word joins and 13 additional palace name edits.

The revised selector passed 7,623 state records and 1,012 video snapshots across three menu fixtures. All eight forest runs matched Laurel, including movement after closing Inventory, across 54,517 frames and 104 pictures. No general claim about encounter rates follows from eight replays.

The campaign includes 19,700 army frames. All 6,684 throne battle pictures agree. The [earlier transient memory observations](hawthorn.md) remain unresolved for three values. Thomas’s English reply takes 11 extra frames that are absorbed by the next button press. The directory checks include 3,072 entries, 473,605 probes, 1,662 bank 53 markers and 128 bank 55 markers.

Three cores passed 12 boot cases, nine writes, 27 reloads, 171 screenshots and six custom-name imports. See [save evidence](sycamore-saves.md) for how the independent observer checks blinking and portrait animation. All 418 video RAM and party captures agree. The controller recordings reach 68 scripts in parts of eight openings. They visit 29 of the 67 scripts with tracked English. Much of the game remains in Japanese.

## Reproduce locally

Use the existing private source data, archived parent controls and approved animation observations. For fresh recordings replace `--recheck work/sycamore/guard` with `--capture` and an unused folder under work. Staging checks the existing file and refuses conflicting bytes.

```sh
python3 -B -m tools.sycamore --recheck work/sycamore/guard --stage
python3 -B -m unittest -v tests.test_sycamore tests.test_sycamore_saves tests.test_story_map
```
