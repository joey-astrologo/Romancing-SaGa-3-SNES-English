# Loanne Palace · The throne room

[Japanese and English screenshots](../work/larch-palace/evidence/index.html) · [Recorded results](../work/larch-palace/evidence/results.json) · [Builder](../tools/larch_palace.py) · [Name reader](../asm/larch_palace.asm) · [Tests](../tests/test_larch_palace.py)

This private Larch FULL trial translates all of event `861` on Khalid's route. The party enters the throne room, confronts the occupant, wins the fight and reaches the next scene in `B59`. That scene and the remaining Japanese battle commands are outside this trial.

| Image | SHA-256 |
|---|---|
| Larch FULL | `f35a29351c7f0e08aed11466bec3b92d6ce537f9d6db0e0a091c3d3222855df6` |
| Throne trial | `138bc0f8054f9529287c80d426e51c55a0efde62b814a9e57fd29a097a9bd1b7` |

## Mapping the exchange

The preceding conversation in `860` has a partial duplicate in event `414`. Here the controller trace selects `861` on map `04F`. Each full Japanese speech and all eight individual Japanese passages between pauses match exactly once in the SFC event banks.

| Steam | Japanese source, inclusive | English stops | Live words |
|---|---|---:|---|
| 62231 | `FC:3446–3474` | 4 | Loanne, Godwin |
| 62248 | `FC:347D–34E3` | 3 | Godwin, Loanne |
| 62273 | `FC:34EC–3558` | 2 | — |

The Japanese re-encoding resolves 幕 in 黒幕 and 的 in 目的 from the local script. The Steam Japanese newline after 男爵を corresponds to the SFC's automatic line wrap. The builder checks that precise exception and every remaining byte against the original cartridge.

The English text preserves Steam's words and punctuation, including “fiendish bottom.” In line 62248 Steam explicitly uses Godwin where the SFC calls the title Baron. The trial changes that one live command from `4A FD` to `4A 30`. The other Godwin command and both `3B 08` place commands remain live. The reader verifies all bytes of the expanded word, the parent event, the saved limit, the return cursor and the glyph index before loading the corresponding masks. Six measured gaps around the live words are all five pixels wide.

“expecting to see Godwin,” fills the last cell of the first window. An extra newline after that stop initially left an empty row. Letting the game perform its normal wrap keeps the end of the sentence visible as the next two lines scroll in. Every foreground pixel on all nine English stops matches the expected Bold lettering, including text retained in the other speaker's window.

## Controller proof

The final Snes9x pair starts at power-on with blank SRAM. Earlier exploration used a checkpoint to find the walk and a winning set of commands. The verified runs use controller inputs throughout. The existing Loanne approach and five battle returns are unchanged. All 14,699 whole-WRAM samples from frame 51,629 through 66,327 agree.

Walk north starting on 66,031. The party enters map `04F` on 66,101 and starts event `861` on 66,328. The nested call `B4A` starts on 66,333. Steam splits the sentence about Godwin into two stops. English receives one extra five-frame A press starting on 66,670. Both versions accept all the other advances on the same frames.

| Steam | Shared advance frames | Extra English advance |
|---|---|---|
| 62231 | 66,585 · 66,755 · 66,925 | 66,670 |
| 62248 | 67,095 · 67,265 · 67,435 | — |
| 62273 | 67,605 · 67,775 | — |

The battle starts on frame 67,845. Beginning at 68,030, press A for five frames every 40 frames. At steps 1, 2 and 6 use Down, and at step 10 use Up, counting from zero. The gallery shows the chosen first-round techniques for Khalid, Mikhail and Katarina. Confirming the default attack alone lost the fight in an exploratory run.

Both recordings return through `B45` on 74,012, reach `B42` on 74,031 and continue into `B59` on 74,054. All 23,200 field samples through 74,828 match on event, map, position, activity, RNG cursor, party digest and player name. All 6,168 battle frames match on the visible 256 × 224 image and the full contents of bank `7F`.

There are **18 differences in bank 7E samples** taken during video refresh. The check covers `2000–AFFF` and `F000–F4FF` in that bank and pins the precise differing frames and both hashes for each. A separate checkpoint comparison reproduced those hashes and found one to seven changed bytes per affected frame, all within `2000–AFFF`. The significance of those intermediate bytes remains unresolved. No change appeared in the visible battle, recorded party, RNG cursor, victory or subsequent event. This comparison covers one winning controller schedule.

## Storage and checks

The 915-byte script starts at `53:6800` and ends at `53:6B93` exclusive. The builder replaces the fallback jump at `53:4627` with a jump to `53:7000`. The table and masks occupy `53:7100–712F` and `53:7200–767F`. The original `FC` script remains intact. Tests reverse all allowed edits and require an exact restoration of Larch FULL.

The Mesen probes check all 3,072 event lookups and 229,379 glyph dispatch samples. The new 163 block starts bring the bank's total to 1,610. The playback visits all 163 in order.

Run the targeted tests with the project's private data and assembler available.

```sh
PYTHONPATH=. python3 -B -m unittest discover -s tests -p 'test_larch_palace.py'
```

To regenerate both recordings and probes in a fresh directory, use the local emulator setup.

```python
from tools import larch_palace as p

base = p.SOURCE.read_bytes()
trial = p.build(base)
folder = p.ROOT / "repeat"
p.replay(folder, base, trial)
p.write(folder, base, trial)
```

For a combined trial, retain the matching `control` directory and use `p.capture(folder / "trial", image, candidate=digest)` followed by `p.verify_pair(folder, candidate=digest)`. The strict battle checks flag any change to the measured memory differences.
