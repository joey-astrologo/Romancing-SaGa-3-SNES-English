# Grand Slam on the cartridge

[View paired screenshots](../work/help-paging/native/index.html) · [Read the measured results](../work/help-paging/native/report.json) · [Compare the three speeds](help-paging.md)

This isolated experiment puts the complete Steam description for Grand Slam, skill ID 82 and archive row `skill_help:83`, into the two existing 11-cell rows. The cartridge changes pages every 120 visible frames, approximately two seconds. The [observer](../tests/mesen/help_cart.lua) uses assisted loadouts and ordinary button presses. It leaves all lettering and page changes to the cartridge. The released build is unchanged.

## What passed

The aligned expanded Rowan control and trial booted independently in Mesen. Two controller sequences compared 4,022 frames, 166 screenshot pairs and 12 native uploads. The two games matched on opening events, menu input, selection timing, 384 bytes of actor data per frame, sprites, help maps and background planes. The [verifier](../tools/help_cart.py) matches both pages against exact Steam ink and checks outside the text area. Some screenshots sample a different walking pose. Sprite memory was identical at the corresponding ticks.

- Khalid first sees page one at frame 13713, page two at 13833 and page one again at 13953.
- On the collision run, Down selects Nutcracker at 14312. The uploader cancels the prepared Grand Slam page before it can appear at 14313. Nutcracker appears at 14314, just as on the control.
- Hiding the panel after 91 visible frames pauses the count for 180 frames. The next automatic change lands at 14972. Opening Grand Slam on Thomas starts on page one.

## Scope and risks

The [routine](../asm/help_cart.asm) occupies 622 bytes at 45:6000 and two 1,408-byte pages at 45:6400–6EFF. The builder checks that this region mirrored the original Rowan bank before replacement. It guards five hooks and updates both checksum fields. The isolated SHA-256 is `7bca6cc443c00ca8b13682482108ce9cc997751213a5d2d376c6cda8644ac8a6`.

The first page uses the ordinary redraw. Automatic changes use the secondary transfer queue at 7E:3728 to avoid skipping a sprite update. The controller latch can cancel a pending transfer before DMA. The timer uses 7E:3D8C–8D and compensates for the measured redraw latency on entry and resume. The upload buffer at 7E:372C–3CAB had no reads on the control during frames 13620–15630. The trial had exactly 8,448 reads from the expected uploader per run. Other screens use this memory. Other menu routes, held buttons, different redraw latencies, storage for all descriptions, real hardware and other emulators remain unverified. This proof covers one skill only.

Run `python3 -B -m tools.help_cart` to recheck local captures, or add `--capture --output work/help-paging/rerun` for a fresh private directory and sequential emulator runs. Run `python3 -B -m unittest tests.test_help_cart` for the focused checks.
