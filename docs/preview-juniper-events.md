# Juniper Events · corrected private 4 MiB preview

[ROM](../build/latest-build/RS3-English-Juniper-Events.sfc) · [IPS](../build/latest-build/RS3-JP-v1.1-to-English-Juniper-Events.ips) · [Katarina before and after](../work/sycamore-events/juniper-full/index.html) · [Results](../work/juniper-journal/results.json)

Apply the IPS once to the unheadered Japanese Rev 1 ROM. The resulting file is byte-identical to the ROM above. Keep a backup of existing saves. Juniper Events has the same text coverage as [Juniper](preview-juniper.md). It corrects the journal entries. The journal text remains Japanese. The 8 MiB experiments contain later English scenes, setup and battle changes.

| File | SHA-256 |
|---|---|
| 4 MiB ROM | `dca88422335106fa7f6188bb6ce89d400d983aabc36f47530dab8e0e3dbbbe1e` |
| IPS | `860791230ea70e163b1ed825fc7c4c05640da41d09098a0c378206f0a33e66f7` |

## Why a false quest appeared

The field journal reads 41 three-byte conditions at FD:FD46–FDC0. Twelve bytes at the end looked like empty space. An earlier technique font used them. One of the replacement conditions caused “Chase Maximus” to appear alongside the legitimate Godwin entry at the start of Katarina’s route.

The [repair](../tools/sycamore_events.py) moves two 14-byte columns in the skill dictionary and updates two pointers. Three overlapping zero bytes let both columns fit before FD:FFFE. All 123 condition bytes match the original. The menu reader and game progress logic are unchanged. The earlier private files remain available as comparison controls.

## Verification

* The ordinary journal visit matched all 1,331 recorded states and 14 party, progress and inventory snapshots. An assisted 18-entry list confirmed that the real Maximus row still appears at position 11. The two runs match all 27 corresponding Japanese journal pictures.
* All 456 records and 1,304 distinct columns decode identically. Five menu sweeps checked 539 draws and 264 pictures. The moving actor can be at another point in the walking animation.
* Julian and Khalid match the Juniper forest recordings for 25,300 frames each. The save checks cover nine writes, 27 reloads, 171 pictures, six custom and legacy imports and six three-file restarts. The ABC battle route reached frame 10,460.
* The [exporter](../tools/juniper_journal.py) audits every byte outside the patch spans, verifies the native ranges and header, and reads the IPS back before export. No physical result is recorded for this revision.

With the recorded evidence present, run `python3 -B -m tools.juniper_journal --preview` and `python3 -B -m unittest discover -s tests -p 'test_juniper_journal.py'`.
