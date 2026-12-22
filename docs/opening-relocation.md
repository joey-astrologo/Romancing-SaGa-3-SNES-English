# Moving Julian’s Japanese opening within bank FC

The [rebuilt event](opening.md) runs from `FC:E060` in a temporary Mesen cartridge. All four protagonists who use this scene reach the same inn and tavern branches as before. Mikhail and Khalid exercise the two adjacent events through normal gameplay. This gives us a baseline for testing English text that needs more space than the original.

## Reproduce the trial

```sh
python3 -m tools.build
python3 -m tools.regression --opening-relocation --jobs 6
```

The runner includes the dialogue tests. It adds two original Japanese replays and nine replays on the temporary cartridge. The [full command](regression.md#run-locally) also runs the other pilots. Pass the run directory to `python3 -m tools.gallery` and open `work/screenshots.html`. Choose **Julian’s opening · before and after relocation** to compare the captures.

## What changed

The words at file offsets `3C008A` and `3C008C` are shared. The first ends event `845` and starts `846`. The second ends `846` and starts `847`. Both keep their Japanese values. The [builder](../tools/opening_relocation.py) uses the [room experiment’s selector](relocation.md#exact-changes) with a different event number and addresses. These are independent cartridge builds. Each starts with the verified 4 MiB Japanese Rev 1 image after reassembling both events.

| File offset | Changed bytes | Purpose |
|---|---:|---|
| `001B86` | 4 | Call the selector at `FC:E030` after the original lookup. |
| `00FFDC` | 4 | Store checksum complement `E25B` and checksum `1DA4`. |
| `3CE030` | 34 | Preserve the original lookup for every ID except `0846`. For that ID set the start to `E060`, bank to `FC` and exclusive end to `E22B`. |
| `3CE060` | 459 | Copy all 110 reconstructed Japanese records, including the seven speech windows. |

The [tests](../tests/test_opening_relocation.py) pin the trial image digest and restore these four spans to reproduce the source. The runtime audit checks the checksum, the 501 changed bytes, every gap and all 3,072 original event ranges and payloads. The runner discards the temporary ROM after each replay.

## What the live checks cover

| Paired routes | Evidence |
|---|---|
| Julian | Seven original pauses and window regions, including the name command. Handoff to `848` on frame 1822 with the slower confirmation schedule. |
| Fixed and renamed | Sarah’s two-byte table name and her eight-byte player name. Check the source, actual name bytes, resume address and rendered line. |
| Julian, Thomas, Sarah and Ellen through the tavern | Check the skipped party member, live arguments, map transition, all seven windows and the transfer to `848`. Continue through `849`, the [tavern exchange](tavern.md) and its diverging branches. |
| Mikhail | Follow `800 → 844 → 848 → 849 → 845 → 852`. Check 91 dispatches in `845`, from `FC:12E6` to the jump at `FC:1396`. Capture the announcement about Monika on frame 5800. |
| Khalid | Follow `800 → 847 → 84A → 84C`. Check 567 dispatches in `847`, including name reads and the final jump at `FC:1833`. Compare three tavern screens. |

All pairs use the same reset fixture and FF SRAM. The regular cold starts remain separate. In the original runs the [Lua observer](../tests/mesen/opening.lua) watches for CPU data reads in the 3,415 candidate bytes from `FC:E029` through `FC:ED7F`. In the trial it fails on reads from the old copy at `FC:1399–1563`. Every selector call must match its event ID and frame, including calls outside the opening.

The checker validates the moved bounds before mapping script addresses back to the original range. The name instruction moves from `FC:1509` to `FC:E1D0`. The temporary name bytes still start at `7E:D56D`. Execution resumes at `FC:E1D2`. The final target is read at `FC:E229`. The comparison keeps every frame number, operand, RAM address, neighboring dispatch and subsequent event. All 110 record starts must occur in the relocated copy across the replays.

In `results.json`, `opening_relocation` contains the byte audit, paired traces, neighbor counts and full-frame differences. Both copies must pass the same [reviewed visual checks](regression.md#review-a-failure). The full-frame list also records differences outside those comparisons, such as a walking portrait or moving actors behind the text.

These tests cover the observed routes in Mesen. Other scenes could still use the candidate bytes. The [first English cartridge line](first-line.md) uses this layout to test the first sentence against the [memory preview](opening-layout.md). The remaining English windows still need cartridge tests.
