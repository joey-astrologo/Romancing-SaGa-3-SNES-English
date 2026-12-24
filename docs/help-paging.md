# Automatic paging study

[Play two seconds alongside either alternative](../work/help-paging/index.html) · [Review the measured transitions](../work/help-paging/report.json) · [See all 145 help layouts](help-fidelity.md)

The selected default is **two seconds per page** at roughly 60 frames per second. The comparison also includes three and 4.5 seconds. Start with Grand Slam, then try Lunar Light. Both use the complete Steam wording with the bracketed targeting information. The player only needs the ordinary menu controls. The two-second interval makes the second page appear sooner. An uninterrupted cycle returns to page one after four seconds. The playable Rowan build remains unchanged. The separate [cartridge proof](help-cart.md) implements one skill privately.

## What happens on each selection

- A new skill or actor starts on page one. Moving twice half a second apart selects the next two rows immediately. Aim and Parhelion have a single page and stay still.
- Leaving the help panel suspends its timer. Both recorded examples spend 91 visible frames on page one before hiding. The next visible frame is number 92. While hidden, the Skills timer pauses for 180 frames and the Spells timer for 189.
- Returning with the same skill on a different actor restarts on page one. This was checked from Khalid to Thomas and from Thomas to Sarah with the previous actor on page one at two seconds and page two at the longer intervals.

| Menu | Assisted entries | First visible map | First change at 120 frames | First change at 180 frames | First change at 270 frames |
| --- | --- | ---: | ---: | ---: | ---: |
| Skills | Grand Slam, Nutcracker, Aim | 13713 | 13833 | 13893 | 13983 |
| Spells | Lunar Light, Ray of Hope, Parhelion | 13692 | 13812 | 13872 | 13962 |

## What the comparison establishes

The unchanged Rowan cartridge boots through Julian’s opening. A private checkpoint at frame 13300 supplies the common starting state. The [Lua script](../tests/mesen/help_paging.lua) equips the same three entries for two actors in each assisted case. It sends identical controller inputs for the control and all three speed trials. These are debug loadouts. They establish display behavior without establishing that the characters could acquire those abilities at this point in play.

The test checks each original foreground before drawing page one in temporary staging RAM. The timer waits for both active tilemap rows and a matching foreground in VRAM. Subsequent page turns replace only the active foreground bytes at VRAM 7760. A hidden previous row can remain in the staging buffer until another draw overwrites it. The verifier checks those residual bytes against their previous source. The script changes no saved inventory or cartridge bytes.

Across **eight paired trials**, the [verifier](../tools/help_paging.py) compares 2,011 consecutive frames each. Controller samples, character data, selection and draw calls, cursor, complete sprite memory, help maps and background planes match the unpaged control. The foreground must match the appropriate exact help masks whenever visible. All 668 paired screenshots were checked against the expected text pixels and surroundings. The PNG capture sometimes samples a different walking pose. The direct sprite checks match on those same ticks. Playback uses a subset of frames, so walking looks stepped. The viewer has no audio.

## Input on the change frame

Two additional test sequences move the cursor on the tick that would otherwise begin the second page. Grand Slam reaches 120 visible frames on tick 14312. The newly selected Nutcracker replaces it, and Grand Slam never presents the queued second page at 14313. The matching test for Lunar Light and Ray of Hope covers expiry at 14292. The next selection begins on its own page one in both cases.

## Timing and implementation risk

The timer logic requires a selected actor and skill, a page index and a visible-frame counter. At two seconds, seven bits hold 120 and the eighth can identify the page. The 270-frame option would need a wider counter. A new selection must invalidate any queued old page before it can draw.

The more demanding part is moving the graphics without interrupting ordinary input and redraws. The longest tested automatic swaps replace 704 foreground bytes. Two full 13-cell rows would use 832 foreground bytes or 1,664 bytes for both planes. The debugger writes cost no emulated CPU time. This trial cannot prove a cartridge routine will meet the game’s per-frame transfer budget. It also does not solve storage or the extra row allocation needed by many [other descriptions](help-fidelity.md).

The [private cartridge trial](help-cart.md) checks one pre-rendered pair through the native uploader. The natural control remains Rowan without the script.

Run `python3 -B -m tools.help_paging` to recheck the saved runs and refresh the local page. To repeat all thirteen emulator launches sequentially, use `python3 -B -m tools.help_paging --capture --output work/help-paging-rerun` with a fresh directory. Run `python3 -B -m unittest tests.test_help_paging` for the counter, selection and capture checks.
