# English cartridge compatibility

The [English cartridge](english-cartridge.md) changes the font entry point shared with the rest of the game. The first compatibility tests check that the original startup still works and that the translated room behaves consistently on three other emulators.

## Run it

Use the [regression setup](regression.md#run-locally) and the private Japanese Rev 1 and remaster inputs. From the project root run

```sh
python3 -m tools.build
python3 -m tools.regression --english --cores --jobs 3
```

Pass the directory printed on the first line to `python3 -m tools.gallery`. Open `work/screenshots.html` and select a moment under **English cartridge · Four emulators**. The four panels show the actual emulator colors. The gallery corrects the display aspect of the double-width Accuracy captures. The original PNGs stay in the run directory.

## Cold boots

For each core the [runner](../tools/regression.py) launches a fresh [libretro worker](../tools/core_boot.py) with a private copy of the game and 8 KiB of SRAM. It runs the Japanese image and the temporary English image with the same four fills. The fills are all FF, all 00, all 60 and mixed bytes from seed `0x525333`. No controller input or savestate is used during these boot tests.

The worker captures frames 100, 400 and 1,000. Each image must match the existing [Japanese reference](../tests/mesen/japanese.json) for that core. Both images must also pass with the same seed digest. This adds 12 English boot sessions and 36 visual comparisons.

| Core | SRAM setup | Room evidence |
|---|---|---|
| bsnes 115 | Private SRAM file, size checked after unload | Full screens |
| bsnes2014 Accuracy v094 3c1394e | Buffer written and read back | Full screens and six work RAM samples per choice |
| Snes9x 1.63 af870e0 | Buffer written and read back | Full screens and six work RAM samples per choice |

Standard bsnes exposes neither the SRAM buffer nor work RAM through the tested interface. We can verify which file it received and the pictures it returned. We cannot verify its internal story flag or initial SRAM bytes directly.

## Replaying Katarina’s choices

Each of the six replays starts from power-on with FF SRAM and follows Katarina’s [controller schedule](../tests/mesen/opening.lua). These runs use no Mesen reset snapshot, text injection or writes to work RAM. The two input sequences differ only by Down on frames 9220 through 9223 before confirmation. Wait enters event `40D`. Prepare leaves Katarina in the room.

The [comparison code](../tools/core_room.py) checks three whole frames per route against [fixed hashes](../tests/mesen/core-room.json) from the reviewed English Mesen captures. The runner also requires both live Mesen replays to pass. The fixed hashes keep Mesen’s pulsing palette from changing the expected libretro image between runs. The video capture points use a fixed offset for this scene.

| Screen | Mesen frame | Libretro frame |
|---|---:|---:|
| Question before confirmation | 9170 | 9165 |
| Both answers and selected row | 9260 | 9255 |
| Wait outcome | 9770 | 9765 |
| Prepare outcome | 9420 | 9415 |

Using identical frame numbers initially produced a different brightness on the selected row and seven different pixels in the upper right of the Wait scene. Inspecting adjacent frames showed that the same animation phase occurs five frames earlier on these cores. This is a capture adjustment specific to the room. The input schedule stays fixed. The runner never searches for a nearby matching image or masks the highlight.

All 57,344 pixels of each frame are compared as five-bit red, green and blue channels. Accuracy returns 512 columns in this scene. The checker requires each adjacent pair of columns to be identical before reducing to 256. Standard bsnes uses a darker color curve. The checker reverses its measured channel levels and rejects unknown values. Mesen, Accuracy and Snes9x retain the original color in the upper five bits per channel. To reproduce the reference, use `tools.core_room.fingerprints(folder, "mesen")` on each reviewed Mesen room folder. Verify the animation phase when comparing captures from different runs. The normalized full-screen hashes appear in each core replay’s `observed.json`. Mesen’s separate `observed.json` uses the existing window checks, so its hashes use a different format.

## State checks

Accuracy and Snes9x expose 128 KiB of work RAM. After each sampled frame the worker reads the event ID at `D51B`, the script address at `0078`, the active flag at `0076`, the row and choice count at `D3BF` and `D3C1`, and the low nibble at `F4AA`.

| Frame | Expected result |
|---|---|
| 4060 | First visit to `401`, script at `FA:5842`, story flag 1 |
| 9165 | Question paused at `FA:5881`, story flag 2 |
| 9255 | Two options at `FA:58D0`, row 0 for Wait or 1 for Prepare |
| 9276 | Wait enters `40D` at `FB:0A38` with story flag 3. Prepare ends `401` at `FA:58D5` with flag 2 |
| 9765 or 9415 | Wait advances to `FB:0ADB`. Prepare stays inactive |
| 9800 or 9460 | Wait advances to `FB:0AE0`. Prepare stays inactive |

The first visit began at frame 3999 or 4029 in the Accuracy probes. Both executions were at the same map transition on frame 4060. The return to the room and the two choices use fixed sample times. These checkpoints do not establish equal timing for every instruction in the opening.

Inspect `core.json` in each session for version, capture frames and sampled state. In `results.json`, `english.cores` lists the paired boots and replays. The report also records each English case’s image digest, SRAM digest, reference and count of state samples. The suite covers startup and these two routes. The [save suite](savegame.md) checks persistence after Prepare. Physical hardware and the rest of the game still need separate tests.
