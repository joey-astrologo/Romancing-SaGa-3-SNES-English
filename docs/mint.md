# Mint bow commands

[Paired screenshots](../work/mint/final/index.html) · [Measurements](../work/mint/final/results.json) · [Chive parent](chive.md)

Mint translates Rapid Volley and Shadow Weave in both learned orders on the existing five-cell bow list. The early two-row list can show Rapid Volley by itself. The cartridge retains the seven-cell list, the fifth-row shortcut correction and the original four-cell measurement. The shortest Shadow Weave and Brusque Slice panels still need a wider window.

This is a private emulator trial. It inherits two provisional Sorrel layouts. Chervil remains the playable expanded trial and Juniper Events remains the standard ROM and IPS.

## What changed

The command dispatcher uses the same Steam records and Bold strips as the Caper study. The reader checks the text bank, record length, width, origin and command row. The B handler restores the selected skill after a shortcut. Neither the skill order nor the costs are changed.

In the first trial, the three-cell weapon change drew at a different time, followed by timer differences at frames 58,570 and 67,286 on Sarah and Ellen. A faster exit for unaffected commands fixed that case. Additional late trials found a four-cell command at FD:2DC4 and drift on Sarah’s snow route. The final dispatcher keeps both observed fallbacks on their previous clocks. The two spell exceptions still go through the original spell handler.

The redraw path for Rapid Volley followed by Shadow Weave uses a separate copy of the checked strip reader. It moves some of the wait until after both halves of each label have been copied. The inherited reader and its other users stay in place. This choice depends on the command, row and draw mode. The ROM does not inspect the hero, encounter, random state or frame count to select a delay.

## Evidence

| Route from power-on | Frames | Picture pairs | Additional menu views | Samples with different work RAM |
| --- | ---: | ---: | ---: | ---: |
| Ellen | 226,039 | 23 | 63 | 1,951 |
| Sarah | 198,283 | 24 | 49 | 1,445 |
| Thomas | 116,821 | 18 | 0 | 0 |

All 541,143 controller samples per image agree on the tracked field, event, position, random cursor, party and timer values. Only the six requested bow captures differ in the 65 full-route pairs. Work RAM differs in 112 intervals of 26–33 frames. The digests agree again after each interval. Each of the 112 additional recordings covers 30 samples matched to the full route and checks the exact Bold pixels against the Chive picture. Seven show Rapid Volley alone, 42 put it above Shadow Weave and 63 put it below. These replays repeat portions of the three full routes.

Ten independent checkpoint recordings exercise Defend in the forest and at the pass, and Flee in both skill orders at the pass. The tests check the shortcut, neighboring rows, return after B and the surrounding screen. The forest input used for Flee in earlier experiments did not display Flee. The report uses the pass for those checks.

Mesen checks 47 assisted draws, including malformed geometry, both redraw paths and the earlier controls. All return on the original frame. Nineteen have different master clock readings within that frame, including two spell probes and deliberately invalid layouts. Six width probes agree. These results cover these recordings and do not guarantee identical timing in unvisited battles or on hardware.

## Reproduction

The private image has SHA-256 `ee89368d3220ca16f36f330b73fb3ed38f4bbda190258cacb82820f7273e6ffb`. Run `python3 -B -m tools.mint_check` to reproduce the gallery and measurements from local evidence. Run `python3 -B -m unittest tests.test_mint_commands tests.test_chive_commands tests.test_caper_commands tests.test_caraway_commands tests.test_cumin_walk tests.test_cumin_progress` for the associated regression suite.

For a fresh recording, use `tools.mint_replay.record`, `clocks`, `checkpoints` and `panels` with empty output folders. Keep the Chive trial, Caraway survey, original controller tapes and Mesen fixture available. The short recordings start from pre-menu checkpoints and must match each corresponding power-on excerpt in full.
