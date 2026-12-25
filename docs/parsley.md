# Parsley verification

[Gallery](../work/parsley/rescue/index.html) · [Story coverage](../work/story-map/parsley/index.html) · [Prison](../work/parsley/prison/index.html) · [Battle](../work/parsley/battle/index.html) · [Raw measurements](../work/parsley/rescue/results.json) · [FXPak Pro checklist](hardware-parsley.md)

The private 8 MiB cartridge is `01f462ea17fc84c39e3494b8e5686399b43e451b3b19bb8514ad42e02ae97d14`. Both installation orders produce identical images. The rescue comparison holds the battle edit constant and the battle comparison holds the prison edit constant. The standard 4 MiB Juniper Events pair is separate.

## Rescue and return

The [rescue](oregano-escape.md) uses nine Steam entries in 412 and one in 413. The latter is a conditional response when Katarina has the key. Two assisted tests set the key flag to each value, recording both the Japanese and English branches. The tracker counts 413 among the translated scripts and leaves its normal visit open. There are 453 distinct Steam entries across 148 scripts. Of 154 scripts reached on eight opening routes, 85 contain at least one translated passage.

The English rescue has 14 pauses. The same controller sequence reaches B59 at tick 11,824 on both cartridges. Deliberately slower reading reaches it at 12,944. Three temporary names exercise the player name join. Ten recordings cover 174 captures, 312 visible rows including retained lines, and 35 five-pixel word gaps. On the earlier arrest tape, the first prison line is still fading at tick 11,170. Its 644 bright pixels match the fully lit lettering on the matched tape.

The later 34,700-tick walk moves a single B59 press from 12,299 to 12,293. This changes only the test controller. The original inventory command restores gear at 11,822, the first Tatyana contact remains at 19,651 and all 13 reference pictures agree. The last 11,410 frames match across full work RAM. The stored end of the rescue script changes from $0E28 to $D396. The inactive return address in 496 changes for ten ticks at the gate. The main walk and two alternate controller timings check that the interpreter is inactive during those ticks.

## Rapid Volley

[Two title positions and one victory notice](oregano-battle.md) account for all 112 changed frames in 84,903 pairs. The Monika replay shows the existing title. Its 805 differing memory samples in the earlier bedroom recording match the same frames from the independent battle recording. On Sarah’s route, 441 bytes of residual graphics and stack contents remain after the notice. The battle checker identifies the changed bytes and compares the remaining memory. The nine campaign and name-entry replays compare 369 still pictures and their associated data.

## Reproduction

Run `python3 -B -m tools.parsley_preview --stage` to check existing recordings and stage the private trial. For new recordings use `python3 -B -m tools.parsley` with empty job destinations and the earlier private files available. The optional job names are listed in [the recorder](../tools/parsley.py). The storage directory for the private expanded trial is separate from the standard ROM and IPS.

The two directory probes each check all 3,072 entries, 5,437 English positions in bank 53, 391 in bank 55 and 229,379 routing samples. The smaller scripts and menus still have untranslated branches. The actual hardware pass remains open.

The targeted regression run selected 180 earlier tests. One waited for the keyboard recordings and passed on rerun. All eight new integration tests passed. To rerun all 188 cases on the completed recordings, use the following command.

```sh
python3 -B -m unittest tests/test_parsley.py tests/test_oregano.py tests/test_oregano_escape.py tests/test_oregano_battle.py tests/test_marjoram*.py tests/test_fennel*.py tests/test_dill*.py tests/test_sage*.py tests/test_chestnut_spells.py tests/test_savegame.py tests/test_sycamore_saves.py
```
