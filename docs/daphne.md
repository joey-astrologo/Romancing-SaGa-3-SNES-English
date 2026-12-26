# Daphne combat review

[Final paired screenshots](../work/daphne/final/index.html) · [Earlier route](../work/daphne/proof/index.html)

The controller journey into the Archfiend Palace shows two red enemy targets, Charl's blue header and the Aim command on his Long Spear panel. The local Steam records match the Japanese cartridge entries below. The overlay displays the complete English names in Bold.

| English | Japanese | Cartridge | Steam table and slot | Tested events |
|---|---|---|---|---|
| Kamaitachi | かまいたち | FD:0E00 | enemies 112 | B3B, B44 |
| Firespit | 鬼火 | FD:1180 | enemies 224 | B44, 57D |
| Charl | シャール | FD:1500 | characters 16 | B3B, B44, 57D |
| Aim | エイミング | FD:2C2A | skills 113 | B3B, B44, 57D |

This covers the first two party positions for enemy targets and Charl in the second position for the actor header and weapon panel. Aim must occur on row two with a six-cell command and the native ten-byte entry. The restore path checks the same request. Other actors, formations, names and action announcements keep their prior readers.

## Layout for final polish

Charl, Kamaitachi and Aim start three clear pixels into their native panels. Their measured right margins are 36, 23 and 69 pixels respectively. All are left-aligned lists or headers. No speech punctuation is involved.

Firespit needs 40 pixels of ink. The original 34-pixel target field cannot contain it. The first trial extended the frame two tiles to the right, leaving margins of 3 and 9. That extension obscured the tip of a fire sprite during the last encounter. The final version adds only one tile and uses 2 clear pixels on both sides. The frame still begins at x24. Its last visible pixel is x79. The verifier compares every pixel at x80 and farther right to the original throughout both 54-frame displays. This also preserves the standard alignment with the other windows and avoids writing to the preceding tile column.

| Frame 161178 | Native | Wider trial | Final |
|---|---|---|---|
| Upper flame | [Before](../work/daphne/aligned/161178-base.png) | [Two extra tiles](../work/daphne/aligned/161178-trial.png) | [One extra tile](../work/daphne/final/161178-trial.png) |

## Evidence

The final isolated parent is Flax `644a4cda`. Its child is `cdcb2a153d494079db7636c60ca9c7078d64e571235e4b089dce74211eecc938`. Both start from power-on with the same Flax return inputs. The verifier binds the paired control to 122 separate artifacts from Flax's recorded return.

- All 169,771 field records have the same controls, events, coordinates, clock, random cursor, wallet and party digest. Six cold CPU snapshots match. The full WRAM digest differs from frame 154039 through the end because renderer scratch and popped stack bytes persist. Sampled differences are restricted to the documented drawing workspace and stack offsets in `daphne_check.SLOTS`.
- A second recording from each side's own frame 153960 checkpoint reproduces its corresponding cold field log. Of 11,290 native video frames, only 314 change. Four windows show Kamaitachi, two show Firespit and four show Charl with Aim. Progressive row transfers can display just half the command on the first frame. The other pixels, cursor owner, random cursor, field and bank 7F samples agree. Nine of 107 sampled CPU headers differ during drawing. The changes clear before the end of battle.
- The controller cancellation replay opens Defend, returns to Aim, targets the enemy, cancels and repeats. It covers 625 more frames, with 481 visible differences confined to those labels. Eight CPU snapshots agree.
- The assisted Mesen fixtures issue 111 requests per cartridge. They compare exact graphics buffers, return registers, stack pointer, clocks, scanlines and frame. Eleven target and header calls plus three primary and three restored Aim calls use English. All 94 other requests retain their prior graphics. Older covered target names and commands retain their prior clocks. In isolated positive calls Kamaitachi and Firespit return 20 and 10 master clocks earlier. Charl returns 238 clocks later, one scanline later. Aim ends 122 clocks and one scanline earlier on the initial draw and 38 clocks later on restore. Some synthetic mismatches also shift by up to one scanline. The result is scoped to the measured inputs and is not a global cycle-equivalence claim.

### Why the Flax route differs

The first trial used Dogrose over Nigella and the older Gon tape. That paired proof covers 17 normal windows across 691 changed frames. Earlier translated scenes in Flax changed the approach of a roaming enemy in the second fight. Loading the earlier state in either ROM reproduced its original gameplay fields, and loading the Flax state reproduced its own later contact. Removing the three A ticks at 155512 left 449 paired samples unchanged for each start. The enemy reached the party 34 frames later, at the battle transition 155695 instead of 155661. The final proof uses the revised Flax journey on **both** sides. No input adjustment is made for the labels.

### Rejected variants

The first delay on Flax left a CPU phase shift after Charl selected a command in the last formation. Moving 224 master clocks from the Aim loop to the Charl loop restores all cold checkpoints. This longer instruction encoding put the first Charl miss branch 131 bytes away, outside the signed range. The intentionally retained `aligned` diagnostic fails the two alternate recruit requests at FD:15C8 and FD:1540. The corrected branch runs backward by 21 bytes to a copy of the same JML at 6D:59F0. The other three forward exits still reach 6D:5A88. All four destinations and the failed recruit fixture are regression tests. Use `compact` for integration.

## Reproduction and storage

`tools.daphne.compact_edits(base)` supplies 26 nonoverlapping edits. The additions use checked 6D mirrors in 5800–5B7F, 8100–85FF and 8700–8EFF. The builder checks earlier readers, expansion references, event ranges and source slots before changing dispatch at 61:8D5A, 61:8D7C, 61:8DC3, 6D:A02A, 6D:A634, 6D:5009, 6D:507A, D9:E503, 68:71F8 and 68:720E. The previous restore reader discarded the high bit of the 256-entry table at 68:6B00. The new reader stores the same low 15 bits and reserves the sign bit for requests with low byte 2A. A full pointer check then distinguishes Aim from aliases. The tests inspect all 256 offsets.

Run `PYTHONPATH=. python3 -B -m unittest tests.test_daphne` to recheck both recorded proofs. For a fresh integrated capture in a new private directory, use the following commands with the image before the overlay as `base`.

```python
from tools import daphne as d, daphne_check as q, flax as f
trial = d.compact(base)
d.u.record(root, base, trial, *f.cold_inputs())
pins = q.digests(root)
result = q.publish(root, base, trial, *f.cold_inputs(), pins=pins, compact=True)
```

Keep both digests with the integration checks. Use `q.verify` with the same arguments to recheck without rewriting the gallery. `q.external(folder, trial, root=root, side='trial', key='return')` links the separate full return recording when available.
