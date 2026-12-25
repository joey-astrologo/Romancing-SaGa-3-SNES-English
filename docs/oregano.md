# Oregano verification

[Comparisons](../work/oregano/arrest/index.html) · [Arrest](../work/oregano/palace/index.html) · [Story tracker](../work/story-map/oregano/index.html) · [Measurements](../work/oregano/arrest/results.json) · [Console checklist](hardware-oregano.md)

Oregano combines Marjoram with the palace confrontation in event 40D. The private 8 MiB SHA-256 is `cbf3b20748964fcebd441393a4f4c78cf79e7bb91211603d0f25d7eb0f619ba7`. The 4 MiB Juniper Events ROM and IPS remain the standard preview.

## Dialogue and choices

The [source comparison](marjoram-intrusion.md) locates thirteen records in the original event. Steam 62684 is a pause without words and 62742 was already present. Only the other eleven add to the ledger, which now tracks 443 text entries across 146 scripts. The number of visited scripts containing English remains 84 out of 154.

Nine recordings on the Marjoram and Oregano cartridges cover the Japanese control with its existing apology, six English cases and both versions of the preparation choice. Three English cases temporarily substitute I, Li or eight Ws to exercise the live name reader. All 354 visible lines and 30 five-pixel joins passed. Choosing to prepare keeps the earlier branch and both pictures.

The English dialogue has 18 manual waits. Its matched controller reaches confiscation at tick 10,738. The earlier sequence reaches it at 10,827 and delayed input at 12,297. The two changed pictures at 11,000 and 11,170 on the earlier sequence also occur in the independent bedroom replay. Both versions reach the next event at 11,122 on that sequence. The cartridge uses the existing controller logic.

## Equipment and field behavior

Four recordings compare 329 bytes immediately before and after the confiscation command. The assisted pair adds protected equipment and an item near the storage cap. In both cases the resulting inventory, gear, storage and cell picture agree with Marjoram. The player’s saved name is checked separately from the interpreter’s inactive name buffer.

The 34,700-tick inn walk uses a separate controller schedule. All 25,380 party and event samples from tick 9,320 match Fennel. A small camera difference lasts from 10,039 through 10,051. Nine later processor and sound samples and twelve pictures match exactly. From tick 12,033 on, the separate memory comparison excludes three scratch ranges at $0161–016E, $1930–193B and $D502–D505. The Marjoram comparison checks the exact allowed byte pairs in saved snapshots and rejects other changes. The 95 town and palace replays include 413 pictures.

## Routing and regression

The new stream starts at $53C300 and ends at $53C9B2. The six retired guard glyphs no longer dispatch from bank 42. The two expanded directory checks each compare 3,072 slots and 229,379 marker positions. Bank 53 has 5,235 active positions and bank 55 has 391. A separate lower-bank sweep checks 244,226 positions. Earlier recordings and cartridge hashes remain separate.

Run `python3 -B -m tools.oregano_preview --stage` to recheck the private recordings and copy the matching trial. The recorder is `python3 -B -m tools.oregano` with optional job names. The arrest and equipment recorder is `python3 -B -m tools.oregano_palace --record`. Both recorders expect empty capture locations and the existing private controls. The longer walk uses the matching combined cartridge under `work/marjoram-intrusion/town`. Run `python3 -B -m tools.juniper_journal --preview` for the standard pair.

The regression suite passed 160 earlier tests and eight Oregano tests. The latter include a rejected replacement for an existing file, changed equipment snapshots, the six retired markers, the dialogue count, local links and negative report checks.

```sh
python3 -B -m unittest tests/test_oregano.py tests/test_marjoram*.py tests/test_fennel*.py tests/test_dill*.py tests/test_sage*.py tests/test_chestnut_spells.py tests/test_savegame.py tests/test_sycamore_saves.py
```
