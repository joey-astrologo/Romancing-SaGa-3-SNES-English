# Editing an English default name

[Rowan before and after](../work/creation-delete/index.html) · [Empty name, re-entry and confirmation](../work/creation-empty/verified/index.html) · [Hardware record](hardware-rowan.md)

Julian originally occupies four kana cells. The Japanese controller replay goes from four to three to two to one to zero. B on zero leaves it empty. Rowan drew the entire English default as a single label until B discarded that label and redrew the surviving Japanese cells.

On the first B press in the letter grid, the [replacement routine](../asm/creation_delete.asm) verifies the actor and default prefix, then copies the corresponding English letters into the existing eight-byte field and updates the length. The game's ordinary delete routine removes the last letter. Six presses take Julian through Julia, Juli, Jul, Ju and J to empty. Black letters are committed. The blue letter previews the current key. Custom names still use the existing proportional renderer, and an untouched default still uses the native identity for dialogue and saves. This also preserves older players' deliberately entered names.

The deletion hook fits the earlier 77-byte block at E6:ED08. The second fix changes five bytes at C5:87FE. B from the keyboard heading now queues the same English roster graphics as the first visit. It restores the Male or Female heading, Gender and the selected value. Both changes keep the existing menu controls.

## Evidence

The [rapid-input check](../work/creation-fast/verified/index.html) compares all 222 frames from two controller runs with Julian and Katarina. Nine B presses four frames apart and two A presses exercise editing, empty input and retyping. The visible roster name, tilemap and text masks stay English.

- Mesen verified 152 observations for eight actors per cartridge size. Each check covers the name, count, ink, preview and unused space. The 4 MiB trial also passed 440 observations across empty Start and OK, cancelling, reselecting, editing, confirming and lowercase input.
- Mesen compared 1,088 bytes of roster tiles on return for all eight heroes on both sizes. Snes9x compared Julian and Sarah on both. The redraw leaves the selector state and frame numbers intact.
- Snes9x saved and loaded Katarina as ABC. The same ABC save reloaded in Snes9x, bsnes and bsnes 2014 accuracy. A separate controller run took Julian as ABC to his first command. After allowing for the tavern pacing, both sizes gave identical frames at each of the eight captures. The six English deletions produce a different encounter schedule from the old four-button recording. The historical check remains in place for prior builds.

Run `python3 -B -m tools.creation_delete --stage` to reconstruct the aligned 8 MiB Rowan comparison and verify the retained recordings. Pass `--record work/another-keyboard-run` with a fresh path to capture new evidence. This command preserves the tester’s original ROM and saves. The [separate retest](../work/rowan-hardware/RS3-Rowan-ExHiROM-Names.sfc) has emulator coverage only.
