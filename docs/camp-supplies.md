# Supplies and Thomas · Steam event 853

[Compare all four speeches and the edited names](../work/camp-supplies/index.html) · [Five Mesen replays](../work/camp-supplies/b647cb4c/results.json) · [Builder and verifier](../tools/camp_supplies.py)

This trial starts from the expanded English council and MP image. The compiled 1,232-byte script occupies 42:3000–34CF. The earlier body in 43 remains available as a control. The 4 MiB Rowan preview keeps its existing script.

The compiler reads four English lines from the private database and checks every word and punctuation mark after reflow. Mikhail’s supply instructions use two stops, including the reminder to look through the inventory. The question gains a stop after “I'm starting to wonder” so that an edited name can use its own row. Thomas’s reply uses all six Steam stops. The last window ends with the name, a period and “Thanks.” The previously approved “Our trek to Podorui” remains in the side-by-side version.

## Name and timing checks

- The game reads the original Monika, Thomas and Podorui slots. The town starts on the seventh 16-pixel block. Its masks include the start of the following word and leave all four word gaps at five pixels. The last block comes from the same complete row. English edited names include the period. The native Japanese fallback keeps its existing handling.
- The five setups use the default name, two native edits, Luna and eight W characters. Each captures all 209 marked draws, 11 changed screens and the unmodified pages on either side. The pixel check accounts for older lines remaining on screen while the four-row window scrolls.
- The assisted room enters 853 at frame 13,809 and the last item grant completes at 13,852 in the controls and the trial. The 64-byte inventory snapshots agree. All five runs reach B35 at 16,448, exactly 900 frames later on this input schedule. The extra time includes five additional stops. The name substitutions are local to the lookup and the original party bytes are restored immediately.

The previous comparison is [Hazel](camp-hazel.md). Recheck this trial alongside the separate literal route builds with `python3 -B -m tools.juniper_trial --council-only`.
