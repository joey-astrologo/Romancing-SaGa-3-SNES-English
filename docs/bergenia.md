# Bergenia · Timed army messages

[Playback and gallery](../work/bergenia/index.html) · [Verification](../work/bergenia/verified.json) · [Focused tests](../work/bergenia/combined.log) · [Layout](../tools/army_cues.py) · [Renderer](../tools/army_prefetch.py)

All sixteen entries in the speech and waits group now display English. Fourteen use the Steam text. The two SFC drafts are the Loanne weather report and the goblin attack. Entry 36 still prints a live value. The directory has 122 complete messages of the 153 containing words. Thirty entries with substitutions and the partially translated award remain.

## Sound and pauses

The native command stream still controls sound, scrolling and button waits. The first English trial drew words early and repeated a finished tile while the sounds continued. The revised heading reveals “Battle”, “re”, “po” and the ending on the four sound cues. The message from Radom follows the same principle. The comparison player holds selected screenshots for their original frame intervals and is silent.

The castle gate instructions in 180 put “gate rooms.” after a manual page break, preserving the two scrolling rows that follow. The original SFC has three button waits in this entry. The assisted fixture sends a five-frame A press every 48 frames in entries 66, 180 and 236. Full campaign checks are deferred to Phase 7.

## Transfer and timing checks

The earlier mode still draws single masks in 66, 69 and 236. All other pages use the tile transfers introduced in Cowslip. The reader doubles an inverted index to find an even address in bank 65. Duplicate transfer records share space. Bank 7C holds the artwork. The ordinary branch uses 350 clocks of padding and the shared delay falls by 412 clocks.

Five draws in 62 and 180 need four columns. In the preceding three-column draw, the 14-byte transfers prepare the first tile in an unmapped slot. The following draw completes the two halves of the first tile with 12 bytes each and sends the other three columns in full. Each step still transfers 74 or 136 bytes in six requests. The transfer test reconstructs the final pixels from the installed ROM data including both halves of these five tiles.

The saved Snes9x encounter covers 440 draws in the timed scripts. All 9,135 timing samples agree with Cowslip. The 105 paired captures include the number, prompts and scrolls. Arrow pixels match the reference. The previous army checks add 36,260 state samples and verify earlier graphics. Run `python3 -B -m unittest tests.test_army_beats` for the focused checks. Run `python3 -B -m tools.bergenia` to verify and stage the private ROM and IPS.
