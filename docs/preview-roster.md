# Roster preview

[Play the ROM](../build/latest-build/RS3-English-Roster.sfc) · [IPS patch](../build/latest-build/RS3-JP-v1.1-to-English-Roster.ips) · [Screenshot gallery](../work/roster-preview.html) · [Test report](../work/roster1/results.json)

Open **RS3-English-Roster.sfc** directly or apply the IPS once to a clean, headerless Japanese Rev 1 image. The result is 4 MiB. Keep a separate save directory for this preview. The original Japanese cartridge and earlier English builds can display English custom name bytes incorrectly.

This partial translation includes the [Names preview](preview-names.md). It now covers 101 translated passages in 52 relocated scripts beyond the four-event pilot.

## Things to try

- In Katarina’s opening, choose Prepare and open the menu. Look for **Katarina** in the party list and equipment header. The bottom option opens **Save**. Try filling a file and selecting it again. Move right to choose **No** if you want to keep it.
- In Julian’s first forest battle, have Khalid use **Artful Slash** or **Demilune**. Look for the English call above the action. After battle, inspect his techniques for **Parry**, **Artful Slash** and **Sweep**. The descriptions are short adaptations of the SFC help. Demilune comes from Khamsin and the original game provides no help text for it. The gallery’s Demilune menu entry uses a temporary test setup.
- Continue to the war camp after Garuda, or try Mikhail’s opening. In the messenger speech the game looks up **Loanne** while the dialogue runs. The first row fills the 224-pixel window exactly.

The same Bold font is used throughout. Names in the high-resolution party, equipment and save fields occupy eight fixed cells. The new headings and prompts use proportional spacing. Dialogue and battle keep the proportional name renderer from Names. The main menu commands, technique categories, other locations and many later scenes still have Japanese text.

## How the names work

The [party reader](../asm/party_names.asm) requires both the correct actor and an exact match to that actor’s eight original bytes. The eight English default names are display labels. The game still stores the original name bytes. A custom name identical to its own original default is indistinguishable from the default.

The [save reader](../asm/save_labels.asm) at the call from C5:CE33 reads the actor at 7E:43DE and the name at 7E:43E8 from the file being drawn. The shared label reader draws 64 cells from a 1,216-byte table including pointers and deduplicated tiles. Three extra cells for Location share space with the shorter overwrite prompt. Only the Loanne Palace value at FD:1FFA receives a new place label. The other place records keep their normal reader.

## What passed

- The [party checks](party-names.md) cover 21 paired menu cases with 71 name draws, plus an equipment comparison on three cores. Katarina’s ordinary opening supplies the baseline. Additional actors and custom-name cases use a controlled checkpoint.
- The [technique checks](technique-help.md) cover ten menu pairs and 438 combat samples. Artful Slash spent two WP and Demilune spent one. Parry spent zero and had no speech bubble on the tested turn.
- The [camp checks](camp-loanne.md) compare 71,020 paired frame samples across four controller runs, including two timings for Julian. Of 43 screen pairs, only the four edited pages differ. Three additional Mesen cases start the event through an assisted room interaction.
- The standard save suite compares nine writes, 27 reloads and 171 screens across Snes9x, bsnes and bsnes2014 Accuracy. Six additional imports check English ABC and Japanese あいう. A controller run also follows Julian as ABC into combat.
- On Snes9x the previous and current builds produce identical save bytes throughout the overwrite and three-file sequence. The test checks the highlighted choices, verifies canceling preserves every byte, then accepts the overwrite and fills the other two files.
- Six more Snes9x restarts check each selection on two temporary save images. One contains the three default files. The other combines game-written records at their original slot offsets, with Katarina in the first, ABC in the second and あいう in the third. The harness sets the remembered file byte for each restart. Each Continue screen shows the correct names, restores the selected name in memory and leaves the save unchanged.
- Nine Mesen opening pairs, 36 libretro comparisons, 49 scripted routes, all 3,072 event lookups and 1,198 English markers passed. The first combined run reused the unchanged pilot and Japanese opening and script controls from Commands. The Roster recordings are fresh. Earlier inventory and animated battle-graphic sweeps remain on their prior builds. Hardware and full playthroughs remain open.

See the [regression instructions](regression.md#roster-preview) to repeat these checks.

| File | SHA-256 |
| --- | --- |
| ROM | `59f9c206c08ccb4fe1d8569adefe4e1d5a936692c721f62d62c7403bb04b4b30` |
| IPS | `a91bbbb0a82c81a16a4c044e97a9b26fd6c85c2d53628c30b2c5c4089a8ec35b` |
