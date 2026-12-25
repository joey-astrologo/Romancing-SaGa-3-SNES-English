# Saffron A verification

[Progress and paired captures](../work/saffron/timed/A/index.html) · [Story tracker](../work/story-map/saffron-a/index.html) · [Measurements](../work/saffron/timed/A/results.json) · [FXPak Pro checklist](hardware-saffron.md)

The private 8 MiB [test image](../work/saffron-hardware/RS3-Saffron-A-ExHiROM.sfc) has SHA-256 `20b79fbe3bdb5ad5bb637c4f465c685d9175e5f9841a981a0932dfbc2a43b7af`. It retains the earlier [gate indent](../work/snow-leonid/gate.html) and [Bite placement](../work/saffron-actions/spacing/index.html) pending review. Only A has the full combined tests. The standard 4 MiB build and IPS remain [Juniper Events](preview-juniper-events.md).

## From the castle to the inn

[Castle Leonid](saffron-castle.md) adds eight Steam text records across three events. The tracker omits the two pause-only entries. [Pidona](saffron-pidona.md) adds three text records in one event. Steam 58178 needed an assisted party count. A visit to an event can miss whole branches. Across all eight openings, controller tests have reached 75 of the 136 scripts with tracked English. Another 1,448 Japanese matches need review. The directory includes logic and unused slots, so its size cannot measure overall translation progress.

The combined ROM checks the victory dialogue before falling back to the Pidona name reader. In an earlier trial reversing that order changed the approach to Myules at frame 115609. Both A and C now preserve the two victory waits and return to the original route. Both match the controller comparison for 137,415 frames, including 13 victory times, party, player position, random state and money. Thomas ends the inn quest with one jewel and 2,620 aurums. Three pedestrians account for 751 changed pixels in the combined street view. The isolated castle test has 803. Mesen checks all 3,072 event pointers and 229,379 routing samples per layout.

## Battle and menu coverage

- [Spiderweb and Bite](saffron-actions.md) appear in eight controller examples across three protagonists. Spiderweb leaves 35 pixels on either side. Forced fallback cases can differ by a scanline. All 42 spell announcements passed, including the 14 approved adjustments. The 80 lighting logs match Anise.
- [Equipment](saffron-menu.md) uses ten-pixel spacing on unsigned totals, previews and item counts. Signed changes retain their original spacing. Seven Equipment and Inventory comparisons and three shop comparisons passed. Formation checks account for two extra 1,216-byte transfers with the display blanked.
- The [revised companion reader](anise-menu.md) matched 2,880 sampled states across three restarts. Nine writes and 27 reloads passed. Three cores also imported all eight companion saves and each completed a battery save and restart.

## Differences retained in the tests

Removing the Equipment change alone restores the previous Pidona jewel traces. Across four quest cases the [memory check](../tools/saffron_jewel.py) checks 8,108 paired samples. Differences stay within 1F51–1F7A except for eight samples with a single additional changed byte each. The exact values are pinned. The cause of those eight transient bytes is still open. All recorded gameplay fields and pictures agree.

[Eight forest runs](../tools/saffron_forest.py) isolate the difference in later enemy motion to the Equipment change. The first fights, inventory, item use and rewards agree. Across 360 paired menu exits against the earlier Chestnut control, the next fight began within the observation period 287 times before and 286 after. It came earlier 183 times, later 159 times and outside both windows 18 times. The test does not establish identical encounter odds. No randomization or movement routines changed.

## Recheck the private recordings

Run from the project root with the local input files and recordings available.

```sh
python3 -B -m tools.saffron_preview --stage
python3 -B -m unittest tests.test_saffron tests.test_saffron_actions tests.test_saffron_castle tests.test_saffron_pidona tests.test_saffron_menu tests.test_saffron_imports tests.test_snow_leonid tests.test_anise tests.test_story_map tests.test_sequoia_formations
```

The [builder](../tools/saffron_trial.py) reconstructs both layouts and three controls for each. Use its capture function for the journey and record_job for campaign, town, quest, spells and safety. For the separate jewel comparison, use the existing pidona_clue.pair function on the no_menu image under jewel/no_menu before running saffron_jewel.record. The [combined verifier](../tools/saffron_checks.py) checks the evidence against the rebuilt image. The [preview tool](../tools/saffron_preview.py) rejects a mismatched image or an incomplete report.
