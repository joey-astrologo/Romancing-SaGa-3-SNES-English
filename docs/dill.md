# Dill verification

[Before and after](../work/dill/aligned/index.html) · [Story tracker](../work/story-map/dill/index.html) · [Measurements](../work/dill/aligned/results.json) · [FXPak Pro checklist](hardware-dill.md)

The private 8 MiB trial has SHA-256 `b617e79188f75248a37869d1c00f36dce4f2fa5a68955dd31717ffaa24585743`. The standard 4 MiB preview and IPS remain Juniper Events. Keep the expanded image separate.

## Changes

- [The storm](../work/dill/aligned/storm/index.html) completes event 840 with ten additional Steam entries. Two automatic thoughts retain their native 66 and 68 frame holds. The wider layout is provisional pending the [reading comparison](../work/dill-storm/layout.html). The added manual pages use two further advances. No button timing is forced on players.
- [Mikhail](dill-mikhail.md) adds eight entries in 844 and 845. The introductory text scrolls over the moving camp. The normal route runs 330 frames longer. The later 22 pictures match Sage at that offset. The slower route checks late input.
- [Spell shops](dill-menu.md) cover six schools, prices, Forget, the warning, Yes and No, cancellation, insufficient funds and character changes. Eleven paired runs used assisted shop entry. The SFC X button hint has no exact Steam counterpart.
- [Khalid](dill-actions.md) calls out Demilune, Alarm and Lightspeed. Thirteen casts in four positions cover 428 frames. The 121 spell tests include 42 distinct names. All 80 lighting logs match Sage and Thyme.

## What the opening tests measure

Two controller recordings start from reset. Katarina’s route checks the default Monika. Monika’s route types Luna. Four additional runs substitute W, I, Li and eight W’s during the conversation and restore Luna at tick 3400. The [test](../tools/dill_weather.py) checks 306 visible rows against the Bold pixel masks, including earlier text retained while a second speaker talks. This counts repeated rows. The five-pixel word gap fits the widest name. The original wrapping of the chancellor’s first line triggered an extra automatic scroll. The final split keeps all words on screen.

The three longer Monika recordings check every party byte, clock and random cursor through frame 36,999. The only changes in the recorded controls are 12 button samples for the additional pauses. The initial trial changed 2,012 samples on the long-name route after tick 34,988. The final run restores exact state agreement. The scripted walk during the storm starts one frame later and follows the same steps. The six cold town walks and the palace walk return to identical full logs from frame 9,401. All subsequent saved states and pictures match Sage outside Khalid’s new battle panel.

The [reader](../asm/dill_storm.asm) preserves timing on the existing Pidona and Sinon returns and the Yew fallback. Adding an unconditional test in front of them first changed Thomas’s work RAM at tick 6,863. Two partial fixes delayed the first difference to 112,491 and 121,832. The final dispatch matches all 137,415 frames, 68 pictures, 24 memory samples and 13 victory times. Thomas finishes with the jewel and 2,620 aurums. The Castle Leonid walk also matches for all 80,100 controller frames.

## Storage and controls

The marker table at 5D:CC30 covers 53:8400 through 53:9BFF. It preserves 236 earlier positions and adds 440. Two independent probes verify 3,072 event slots and 229,379 samples each. The larger routing suite checks 244,226 probes. Event 840 occupies 53:8A20 through the limit 53:8FE2. The earlier 44:7046 copy stays in place. The builder pins the original data, checks the directory for overlaps and verifies the return guards. Apparent direct references to the new space in the earlier image included the immediate operands near 00:8402 and 00:8428, graphics near 16:5C1B and text data. These checks cannot rule out every unvisited indirect caller.

The Funds replay uses the regular automatic button cadence. A second cartridge with only the storm change reproduces the complete brightness, cost and state logs. Of 6,268 writes, 149 move to an adjacent scanline within vertical blanking. The maximum shift is 708 master clocks. The test requires the same frame and value on every write, identical visible timing, all 90 party and graphics snapshots, and the known torch poses on return.

The six-member Formation test captured three callbacks after Mesen’s stop marker. A clean repeat matched the earlier run through the marker and all captured memory. The test requires the precise three-line suffix on the earlier recording. Skills, Spells and wide-number tests use the aligned folder to avoid triggering an assisted data fixture on normal paths.

The suite compares 360 forest exits and checks nine save writes, 27 reloads, six player imports, 24 companion imports and three further cold restarts. These are emulator results. The new trial awaits physical testing.

## Local verification

Run with the private inputs and retained comparison recordings.

```sh
python3 -B -m tools.dill_preview --stage
python3 -B -m unittest tests/test_dill*.py tests/test_sage*.py
python3 -B -m tools.juniper_journal --preview
```

The complete opening matcher found 34 passages. Eighteen are now included. The 16 matched passages in 842 remain uninstalled. Use the tracker as a count of distinct installed entries and script visits. Some scripts have only partial English coverage.
