# Two more battle spell positions

[Five paired screenshots](../work/magnolia_slots/more/proof/index.html) · [Recorded checks](../work/magnolia_slots/more/proof/results.json) · [First slot trial](magnolia_slots.md) · [Spacing review](../work/magnolia_slots/review.html)

This independent trial on protected Magnolia fills the two Japanese labels seen in the first position study. Sarah’s **Squall** now appears both in her menu and above her character. Thomas’s **Water of Life** fits when it follows Squall. The lettering retains the three-pixel gap before the exclamation mark. The separate centering mockups have no effect on this image.

| Route | How reached | MP | Victory frame |
| --- | --- | --- | --- |
| Sarah, Squall | Assisted school and MP | 6 → 5 | 12335 |
| Thomas, Water of Life after Squall | Assisted second spell entry | 6 → 5 | 12395 |
| Julian, Sunshine | Controller from power-on, signature weapon None | 5 → 4 | 12125 |
| Thomas, Squall after Wind Dart | Assisted school flags | 6 → 5 | Next turn at cutoff |
| Thomas, first-row Squall | Ordinary opening checkpoint | 6 → 5 | 12335 |

## What changed

Sarah’s row uses the same command tiles as Thomas. Her announcement uses the two strips twelve tile rows higher, checked at the measured speech position 0715. Her command reaches VRAM on 10487 and the announcement on 11275. Their frames match the protected parent.

The second Water of Life command needs a five-cell frame for its 70 pixels. The width check intercepts the Squall source only after the existing high-pointer protection and the six wide checks. It requires the BF C0 sequence, Thomas’s actor and battle addresses, the original opening formation value and the command coordinates. The revised panel gains one cell of repeated background and moves the native end tiles by one cell across six tile rows. The first Squall strip stays in place. The original English Water of Life announcement already works for this row.

Widening alone changed the random cursor on frame 10578 and changed the outcome. The retained version skips three temporary Japanese glyphs underneath the replacement second command. The panel transfers on 10579 and 10580 in both runs. Thomas still announces Water of Life on 11430 and the game reaches victory on 12395. The first command starts drawing one frame later and the second finishes one frame earlier. The display samples verify the original reveal times.

## Evidence and limits

The five pairs match on 11,750 party, combat and random-cursor samples. Each pair has 47 display samples including VRAM, sprites, palette and BG3 state. The 6,698 observed brightness writes retain their frame, scanline, prior blanking status and value. The largest horizontal timing difference is 52 master clocks during vertical blank. The harness checks a separate ordinary Thomas opening from power-on and assisted first-row Sunshine, Dragon's Descent, Parhelion and Water of Life. First-row Water of Life returns 622 master clocks later within frame 10572. Its action frames, combat data and announcement match.

The Balm replay protects the unrelated long FD:9A0D item lookup. The first C2:384F return at frame 9111 is 0003 including the hidden high byte. The command traces and stored clocks match protected Magnolia exactly. The 129 data files and five selected frames match the retained Cypress reference. The protected control logged an extra emulator completion callback at 10149 after finishing on 10148. The original Cypress recording and this trial finish on 10148.

The assisted tests change only the documented battle records in memory. They do not demonstrate which spells can be learned together. Other actor positions, widths and orders still need coverage. These checks cover the named cases. The [42-spell rerun](magnolia_slots_matrix.md) is complete. All item replays and the broader campaign matrix would be needed before release.

## Private replay

The parent is `60e56b16a07fab97c5a35735ae71e30f5dbec591be8ba076c067a16c081998d8`. The candidate is `710a57c10bb033b7e8edb0f20dd2c6c8bf70ee1fb67afcba0e5c53b994fd3a51`. The extra code uses 5B:F360–F505 and padding at 5B:DFD2 alongside the earlier slot trial. The protected 5B:DA80 entry is unchanged. The only change inside 5B:DF98–DFD1 is the final nonmatch branch displacement at 5B:DFB5. The new pre-draw check at EA:0F77 uses the previous 5B:DE42 fallback for the selected record.

Run `python3 -B -m unittest tests.test_magnolia_slots tests.test_magnolia_slots_more` with the local recordings available. Use `capture` with a new directory under `work/magnolia_slots/more` for a fresh replay on two workers.

```python
from tools import magnolia_slots_more as slots

image = slots.apply(slots.CART.read_bytes())
results = slots.gallery(slots.PROOF)
```
