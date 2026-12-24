# Combined English preview

[Open the ROM](../build/preview-plus/RS3-English-Plus.sfc) · [IPS patch](../build/preview-plus/RS3-JP-v1.1-to-English-Plus.ips) · [Equipment and battle screenshots](../work/preview-plus.html) · [All items](../work/inventory-sweep.html) · [Map comparisons](../work/map-windows-review.html)

This private preview combines the [52-event dialogue build](compatibility.md), 241 English item names and the moving MISS and STUN graphics. Many lines inside those events, menu headings, descriptions, commands and name entry still use Japanese. The later [expanded preview](preview-expanded.md) adds BLIND and the 14 reviewed inventory labels.

## Try the build

Open the SFC directly or apply the IPS once to a clean, headerless Japanese Rev 1 image. The patch includes the earlier changes. Use separate saves for this preview. The pilot in `build/latest-build` and the dialogue build in `build/preview-52` remain available.

- For equipment, choose 女 and then カタリナ, the fourth woman. Keep the defaults. When she can move in the castle, press **Select**, then **A** twice with a pause between presses. Look for Masquerade, Greatsword, Balm, Faerie Stone and Silk Shirt. Her actual equipment appears in the [three-core comparison](../work/preview-plus.html).
- For dialogue, follow [Julian’s opening](playtest.md#fastest-way-to-see-english) and continue past the tavern. The opening fight can show MISS and STUN. The exact actions vary with input timing.
- For the entire inventory, the [32-page comparison](../work/inventory-sweep.html) uses temporary test stacks. A normal new game starts with the original possessions. IDs 0–254 include 241 English names and 14 Japanese fallbacks. ID 255 denotes an empty slot. See the [name review](item-fit.md) for unresolved matches.

| File | SHA-256 |
|---|---|
| Japanese Rev 1 | `3efa91f18cc6cd012bc213ff421813c113df51e62f68180cc54c782f21616897` |
| Combined SFC | `cc4235c472f25e72886d79f1e7297ac6fe99df16aa41c59485cf18313a39ba63` |
| Combined IPS | `110fae1815e54171d6b262468a4df7ac097f5b0281e2faac3a9d843f41e457c5` |

## How the features fit together

The [builder](../tools/plus.py) starts with pristine Japanese Rev 1. It takes the audited edits from the indexed dialogue build, the 104-byte compressed battle region and the [six inventory edits](inventory.md#storage). It excludes each intermediate checksum and writes the final checksum once. The builder checks reserved storage, overlaps, untouched gaps, all 3,072 original scripts and the IPS round trip. The resulting image is 4 MiB.

An earlier inventory selector at `C5:DE4D` ran during unrelated text draws. Snes9x was still in event 849 on the frame the party should have entered the tavern. Removing the item hook restored the transition. Removing only the sprite changes left the delay in place. The revised [routine](../asm/inventory.asm) handles a whole name from the item-specific call at `C5:D768`. It leaves the common fixed-width reader intact. The original test still requires event 84A on frame 5192 and matching pilot pixels in the tavern.

## Reproduce the checks

Follow [the local setup](regression.md#run-locally), then run the following commands. The second command creates new isolated captures. Omitting `--preview` leaves build outputs alone.

```sh
python3 -m unittest discover -s tests -v
python3 -m tools.plus_check --jobs 6 --preview
```

Use `python3 -m tools.plus_check --recheck "<run directory>"` to repeat the checks on the recorded evidence. The [runner](../tools/plus_check.py) stores private captures and a JSON report under `work/`. The first integrated run reused the unchanged Japanese and pilot comparison captures where applicable. It replayed the corrected English image on all routes.

| Area | Required evidence |
|---|---|
| Dialogue | 3,072 CPU lookups, 24,576 cursor positions, 1,131 translated markers and 98 passages across 49 route pairs. Compare against the indexed build’s timing and tile references. |
| Maps | Fourteen translated windows on three [original maps](map-windows.md), including the four cases that extended past the earlier test camera. These sessions supply map entrances and story flags. |
| Openings | Nine pairs covering eight protagonists in Mesen. Compare script order, frames and reads. Watch the inventory allocations in all four HiROM aliases. These routes never request item labels. |
| Controller input | 39 pairs on bsnes, bsnes2014 Accuracy and Snes9x, including 19 lines on each core. Three additional equipment pairs verify the five starting items, surrounding pixels and available story state. |
| High resolution | The two unfiltered cores show all 1,303 expected ink pixels. bsnes blends neighboring columns. Check 736 fully dark pixels and the entire blended field against the reviewed capture. |
| Inventory | Mesen checks the equipped list, picker and inventory, then all 255 nonempty IDs, including the 15 blue labels, 14 Japanese names and 256 stack counts. Compare all pixels outside translated name fields on each inventory page. |
| Battle | Compare 202 matching hardware snapshots, sprite assignments and all 31 poses of each effect. A faster A-button cadence during Julian’s English pages from frame 1200 through 1649 restores the original event 848 transition at 1672. Battle inputs then agree. |
| Saves | Nine fresh slot-one saves, 27 reloads and 171 screens, with Japanese and pilot transfers. Each test uses private SRAM. |

Other shops and battle fields, ordinary travel to the assisted maps, both post-combat dialogue branches, long campaigns, other save slots and physical hardware remain open.
