# 52-event dialogue preview

[ROM](../build/preview-52/RS3-English-52.sfc) · [IPS](../build/preview-52/RS3-JP-v1.1-to-English-52.ips) · [19 lines on three cores](../work/compatibility.html) · [All 98 passages](../work/multibank-review.html)

This private preview includes the four playable pilot events and 98 replacements across 48 more scripts. Each script can still contain Japanese dialogue. For [item names](inventory.md#english-names-and-japanese-fallback) and [battle graphics](popup-english.md) on the same cartridge, use the [combined preview](preview-plus.md). The four-event pilot remains in `build/latest-build/`.

## Try it

Open the SFC file directly, or apply the IPS to a clean, headerless Japanese Rev 1 ROM. The patch includes the pilot. Keep the preview and your regular saves separate.

- Pick Katarina to see two translated castle lines early in her opening. Follow the [room instructions](playtest.md#more-checks) and choose Wait to reach a further line.
- Pick Khalid to see the brief battle dialogue, including the adjusted timed line.
- Follow Julian through the tavern. Continue past Ellen’s last reply to see the new lines in event `84C`. The gallery includes the wide window that crossed the edge of the earlier test room.

| File | SHA-256 |
|---|---|
| Japanese Rev 1 | `3efa91f18cc6cd012bc213ff421813c113df51e62f68180cc54c782f21616897` |
| Preview SFC | `52fc92eada87e7d6327b180bc4206a150440cc83ad3bf85422b6cbb9a506d707` |
| Preview IPS | `2c12cec20998266b6f2b9af4f94a0d3b722262a959af6deee372ffe7a925a3cb` |

## Emulator checks

The [runner](../tools/compatibility.py) compares the indexed trial with the four-event pilot. It uses new processes, temporary homes and private SRAM. Nine paired Mesen routes cover all eight protagonist selections with both room decisions for Katarina. These are opening paths. The controller supplies the only gameplay inputs after power-on initialization.

- Mesen matched event order, selection frames, room choices and 55 visits to the 19 new lines. All 19 kept their opening and closing frames. The [observer](../tests/mesen/compatibility.lua) saw no reads or execution in the new allocations on the pilot. On the preview, 18,911 script reads were checked against active bounds and cursor offsets. Directory reads followed the expected index and row access order. Font and marker addresses were checked against the active script.
- bsnes, bsnes2014 Accuracy and Snes9x each ran 13 pairs. Four initial SRAM fills, both choices, two opening names, Monika's ride and the tavern account for ten pairs. These checks require matching pilot screenshots and account for relocated instruction pointers on cores that expose work RAM. The other three pairs per core reach 19 translated lines on their original maps. Every new screenshot must contain exactly one complete match for the expected Bold ink. This gives 228 paired screenshots overall, including 57 translated pairs.
- Nine fresh saves and 27 reloads passed 171 screenshot checks. These cover slot one after Prepare, Japanese to preview and preview to Japanese across all nine writer and reader pairs, preview restarts and same-core transfers between the pilot and preview. Each reload must preserve all 8,192 SRAM bytes.

The earlier binary search delayed the Snes9x tavern transition at frame 5192. Restoring just the old selector restored the timing. The [indexed selector](../asm/indexed.asm) now starts at the first possible row for each group of eight event IDs. The original pilot schedule again matches the transition and all tavern screenshots. A separate 30-frame difference on the faster Julian controller route occurs on **both** pilot and preview in Snes9x. The two Snes9x recordings use identical inputs and the same 30-frame shift for those ten captures. Accuracy and Snes9x agree on the resulting dialogue cursors after relocation.

## Reproduce

After [setting up the regression tools](regression.md#run-locally), run the dialogue replay first. Pass its printed run directory to the second command. Omit the preview option to test without exporting files.

```sh
python3 -m tools.multibank_check --jobs 6
python3 -m tools.compatibility --jobs 6 --preview "<dialogue run directory>"
```

Use `python3 -m tools.compatibility --recheck "<compatibility run directory>"` to repeat verification on saved evidence. Each run keeps private traces under `work/`. The first indexed comparison reused the saved Japanese recordings and replayed all 49 English routes. A fresh dialogue run collects both languages again.

Later maps may have unrelated uses of the candidate storage. Long playthroughs, other save slots, physical hardware and the reading time of moving and timed windows remain open. The [rooftop check](original-map.md) uses a supplied entrance and simulated battle outcome.
