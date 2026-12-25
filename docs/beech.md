# Beech · private 8 MiB trial

**Known journal issue** — Beech and the earlier Juniper image can show a false Maximus entry. The [corrected standard preview](preview-juniper-events.md) restores the original conditions. Use that build for journal checks.

[Emulator comparisons](../work/beech/center/index.html) · [Timing and margins](magnolia_center.md) · [Coverage](../work/story-map/beech/index.html) · [Results](../work/beech/center/results.json) · [Tests](../tests/test_beech.py)

The [expanded Beech file](../work/beech-hardware/RS3-Beech-ExHiROM.sfc) has SHA-256 `f495877ef39af5fad64ea5b72325c976c558a249ccaf9f7a74de0e1a2ab7f2a3`. Keep saves separate. The physical cold-boot and save check applies to aligned Rowan. The standard 4 MiB Juniper Events preview remains in `build/latest-build`.

## Battle

Compare the two clear margins inside the speech bubble in game pixels. A difference of at least ten triggers a move. All 14 qualifying names now have matching margins or one extra pixel at the right. The other 28 retain their previous placement. Star Fixer moves 20 pixels left. Binding Thorns is the only rightward move. Each mark has three clear pixels before it.

The combined trial replays the [full position study](magnolia_slots_matrix.md) and the [centered names](magnolia_center.md). All 116 cases, 57 casts and five additional command positions are recorded against the combined SHA. Only the marked cases use the centered reference. The 1,663 matching files include fight state, layer samples, timing and speech captures. Opaque command letters, outlines and costs are checked separately because the background animates behind the panel. The controller examples include Thomas’s Squall and Julian’s Sunshine. Other cases use assisted assignments. Additional rows and casters still need coverage.

The longest extra wait in the separate centering test was 1,714 master clocks. Displayed frames, MP and results agreed. The existing Tremor call spans a blanking interval. Full checks include eight battle items, 19,700 army frames, 1,012 Skills and Spells video samples and 7,623 menu states.

## Palace

[Two shared scripts](throne-farewell.md) supply Steam records 72881 and 72851. The live Lance and Monika references are preserved. Khalid reaches the street on the original frame. Three assisted paths and 18 edited names cover other returns. The 270 tracked Steam records span 69 scripts. Of the 70 scripts reached in the sampled openings, 31 have tracked English. These counts measure coverage of the recordings. They cannot estimate completion of a whole route.

## Character creation and saves

[Age](sycamore-age.md) and [portrait HP and LP](sycamore-portrait.md) use the compact digits. The right-hand profile is still a separate experiment. All observed portrait LP values are 10. The checks cover 135 pictures, 45 VRAM snapshots, the eight default seeds and the ABC forest route. Walk poses have to match previously recorded poses for the same character. The Yes/No pointer appears in its next position one captured sample earlier at Julian frame 733 and decline frame 756. Two additional replays of each confirmed those changes. No command, outcome or seed changed on these routes.

The six keyboard routes preserve the earlier timing traces, 238 camp pictures with only the intended age change and 64 word joins. Twelve boots, nine writes, 27 reloads, six imports and 171 save pictures passed. Event routing covers 3,072 entries and 318 palace markers.

## Later encounters

The first seven forest traces match Catalpa throughout. On the last item the first fight, item use, return and inventory match. Enemy paths diverge at frame 14,575. The Catalpa fight starts at 15,290. Beech stays on the map through 15,999. A strict whole-record comparison remains a negative test.

[120 matching pairs of exit timings](../work/beech/center/exits/results.json) vary two button times after that item. The next contact was earlier 47 times and later 59 times. Fourteen pairs reached neither fight within the observation window. Catalpa reached 75 contacts and Beech 70. Both the party and random cursor are checked up to contact. These observations cover one location. Continue to investigate any persistent shift across locations or changed fight results.

## Reproduction

Run from the project root with the supplied inputs and previous recordings present. Use a fresh folder for capture.

```sh
python3 -B -m tools.beech --capture work/beech/new
python3 -B -m tools.beech --recheck work/beech/center --stage
python3 -B -m unittest discover -s tests -p 'test_beech.py'
```
