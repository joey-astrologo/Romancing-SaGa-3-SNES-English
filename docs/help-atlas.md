# Full native help trial

[Browse all 145 descriptions](../work/help-atlas/paired/index.html) · [Compare real page breaks](../work/help-atlas/paired/breaks.html) · [Measured results](../work/help-atlas/paired/report.json)

This isolated 8 MiB cartridge displays the complete English Steam descriptions for the 103 mapped Skills entries and 42 mapped Spells entries. It does not change the released cartridge. The timer advances every 120 visible frames, approximately two seconds. Selecting another ability or switching actors starts at page one. Hiding the same help pauses its count. Ordinary controls retain priority.

## Text and layout

| Layout | Entries | Display |
| --- | ---: | --- |
| Two lines | 61 | One stationary page |
| Three lines | 48 | Two lines followed by a single line |
| Four lines | 36 | Two full pages |

Both lines use the existing Bold letter shapes in 13 high-resolution cells, allowing 208 ink pixels per line. Page breaks favor sentence boundaries and short complete phrases. Lunar Light keeps the sentence about curing darkness together on the second page. The rightmost ink reaches the full budget on some entries. The checks include the unused fourteenth column to catch spill.

Joining the rendered lines with a space reproduces the archived string, including its descriptor, source spelling and unusual spaces. The [earlier fidelity review](help-fidelity.md) tracks disagreements between languages and potential differences in effect. The experiment changes presentation. It makes no corrections to Steam and offers no claim that every remaster description describes the SFC mechanics correctly.

## Cartridge and memory

The [builder](../tools/help_atlas.py) checks the aligned expanded Rowan parent, the original Japanese lookup for each ID, eight hook sites, the original contents of each expansion mirror and the resulting hash. The trial is `fabd5fd95995658ea14c131ee2c4dc6ae0c3e2cfe2e3e3651c22b278b4f93a32`. No standard builder imports this experiment.

- The [menu routine](../asm/help_atlas.asm) occupies 1,107 bytes at 45:6000. A 27-byte run descriptor at 45:67C0 and an ID-indexed 2,048-byte table at 45:6800 select two 13-cell rows. Unmapped IDs keep the original dispatch.
- Banks 46 and 47 start at offset 2000. Banks 48 through 4C start at 0000. All pages finish below 8000 in each bank. Storing the active plane only takes 190,528 bytes for 229 pages. The current simple allocation gives every page its own address. There are 207 distinct masks, leaving a future opportunity to share repeats.
- The first page expands to the ordinary menu staging area at 7E:2B28. Subsequent turns send 832 low-plane bytes directly from the cartridge through the secondary queue and restore the normal VRAM increment setting. A full two-plane copy through the previous secondary buffer would overlap menu state. All measured controls and trial runs recorded zero accesses to 7E:372C–3CAB from frame 13620 on.
- The main menu initializes four bytes at 7E:3D97–3D9A for ownership, the selected ID, the page and count, and the actor. The observer checks for foreign accesses from the field checkpoint and for uninitialized reads. The controller’s vertical direction handles the measured one-frame difference between opening the menu and moving the cursor. A pending page is canceled if navigation wins at the next transfer.

## Evidence and limits

The [list fixture](../tests/mesen/help_atlas.lua) compares separate Mesen cold boots through frame 13310. It starts from Julian’s party in the field. Khalid’s Parry, Artful Slash and Sweep and Thomas’s Squall appear before any loadout injection in their respective routes. It then assigns all 145 IDs to real list slots in private replay state. Each uses ordinary cursor input. Both cartridges receive the same loadouts. Assisted entries establish rendering and selection behavior without establishing natural acquisition.

All 22,287 visible list frames matched their expected source and trial ink, row maps and right boundaries. Comparisons also cover party data, actor and cursor state, menu mode, full sprite memory and background planes. The [focused fixture](../tests/mesen/help_atlas_focus.lua) moves Down on expiry at 14291 and 14312, hides the panel after 91 visible frames, resumes and switches actors. Both moves suppressed the old queued page. All four paired routes together check **29,874 frames, 465 screenshot pairs and 98 automatic turns**. The asynchronous screenshot API can sample neighboring walking poses. Direct sprite memory matched on every recorded frame.

This is a menu experiment. Equipment changes, assigning or forgetting abilities, actual spell casting, held inputs, other memory users, hardware and other emulators need separate checks. Unsupported or unidentified SFC abilities are outside the 145 mapped descriptions.

Recheck the saved evidence using `python3 -B -m tools.help_atlas`. To record both cartridges sequentially, append `--capture --output work/help-atlas/rerun` with a fresh directory. The optional break comparison uses the separate initial trial in the local parent directory. Run `python3 -B -m unittest tests.test_help_atlas` for the focused tests.
