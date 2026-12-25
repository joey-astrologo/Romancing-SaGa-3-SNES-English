# Archanoid uses Spiderweb and Bite

[Eight controller comparisons](../work/saffron-actions/index.html) · [Bite placement A/B](../work/saffron-actions/spacing/index.html) · [Reader](../asm/saffron_actions.asm) · [Verification](../tools/saffron_actions.py)

The private trial starts with Anise’s corrected roster reader, SHA-256 `d1104c962a63f461bef0598c8a0b4dd0806dca080640fcc3dfa5d63bc9734822`. The default overlay `6fba1481448bf7bf4ea5a6e33cdc28b79a9471994679768a1c32b6101b39c619` changes two upper panels. The lower Archanoid name already appeared in English.

| Steam enemy skill slot | Original address | SFC and Steam Japanese | Steam English | Newly covered actors | Original cell count |
| --- | --- | --- | --- | --- | --- |
| 140 | FD:3738 | スパイダーネット | Spiderweb | 1597, 15A6 | 8 |
| 16 | FD:3260 | 牙 | Bite | 15A6, 15B5 | 1 |

Both original records match the supplied Japanese text, remaster archive and unmodified ten-byte source. An actor here means a battle position. A different enemy using the same action at that position also qualifies.

## Layout

Spiderweb uses the existing eight-cell panel. Its white pixels leave 35 pixels on each side. The renderer preserves the original border and the normal word shape. The three left-side enemy positions use the same two Bite strips installed by [Linden](action-linden.md) at D9:6CB0 and E3:FAB0. The inherited name panel expands the Japanese 24-pixel well to 32 pixels. Its margins are 3 pixels on the left and 10 on the right. The difference of seven is below the ten-pixel centering threshold.

The [separate comparison](../tools/saffron_bite.py) shifts only the ink and outline three pixels right, leaving 6 and 7 pixels. It modifies the two shared strips and checksum, so the existing 1597 reader would move too. Both sets of pictures came from real Snes9x replays starting from the same frame 43,089 checkpoint. The 5,162 sampled CPU headers and inputs agree. The existing position appears at 44,845 and the new one at 48,251. The latter matches the capture from power-on exactly. This alternative has SHA-256 `46a998b669fdf8f8d13997612398b3b672626a76a38f8a4ebaa8d3024a8fe1c3`.

## Controller evidence

| Route | Spiderweb samples | Bite samples | Observations |
| --- | --- | --- | --- |
| Thomas | 43,110 and 47,813 | 48,251 | 137,415 field records through Pidona |
| Khalid | 53,384 | 55,668, 55,853 and 56,942 | Matched early battle and 24,851 street and palace field records |
| Monika | — | 36,203 | After camp with the test name WWWWWWWW, 29,000 combat samples |

The two longer routes sample 7,100 complete images and matching WRAM packets around the affected fights. Exactly 238 frames change, 34 per occurrence. A full-frame comparison requires unchanged pixels outside the top title and checks the complete white and outline masks in each sampled image. Monika has one confirmed picture, identical remaining captures and matching compressed combat and field states. Her replay does not measure the panel duration.

Thomas has 1,942 different WRAM digests and Khalid has 1,012. These changes are confined to title tiles, text scratch and stack bytes. During one intermediate drawing frame per Spiderweb, the cursor is two tiles farther right while the renderer skips the first Japanese glyph. Each event returns to the original action schedule. The tests check the full delta hashes on the standalone pair, all field inputs, party, positions, RNG, Thomas's purse and victory times, and Khalid's palace fight. The actual defense, damage, reward and encounter code stays intact.

## Dispatch and timing

The extended branch at FA:5E41 includes the Spiderweb pointer after the original exact checks. The Crossbolt miss path goes through a three-byte jump at 5E:A16F. The new code checks X, bank FD, draw origin 0105, eight cells and the two actor numbers. It skips one single-byte kana and uses the Crossbolt transfer pattern. The new Bite code follows the original 1597 test at D9:BFB0, preserves the bank, source and origin tests and requires the original one-cell width. It replicates the two existing text and two border transfers and restores the return value of Y. A nonmatch calls the original draw path. The code and Spiderweb tiles use verified mirror bytes within 5E:D300–D7FF. The builder rejects changed original or mirrored bytes, existing long references and stale reader or art data.

The [assisted Mesen probe](../tests/mesen/saffron_actions.lua) substitutes only the action pointer and actor for each name draw. It compares the entry, return, post-alignment registers, rendering buffers and all 2,800 combat records per case. Timings below are master clock differences at the return.

| Case | First | Second | Third |
| --- | --- | --- | --- |
| Match | Spiderweb 1597 −56 | Spiderweb 15A6 −50 | Bite 15A6 0 |
| Edge | Bite 15B5 0 | Existing Bite 1597 0 | Rejected Spiderweb 15B5 +798 |
| Reject | Rejected Bite 1588 +158 | Crossbolt 1588 0 | Rejected Spiderweb 1588 +774 |

The new labels return on the same frame and scanline. Wrong actor tests show the same Japanese pixels, with up to one extra scanline at a recorded boundary. The third assisted action restores a right-side ally after the draw. That artificial placement cuts off the panel edge on both cartridges, so only the transfer and changed rectangle count there. Enemy placement evidence comes from the controller captures. The final forest lighting pictures in the reject fixture are the previously verified native 13,199 and 13,200 phases.

## Reproduction

Use fresh local folders and run with the private files available. Verification accepts an integrated image pair when it differs by exactly this overlay and the controller timing is unchanged.

```python
from tools import saffron_actions as q, saffron_bite as spacing
control = q.parent()
trial = q.apply(control)
q.replay(q.ROOT, control, trial)
print(q.verify(q.ROOT, control, trial, write=True))
spacing.replay()
spacing.review()
```

Run `python3 -B -m unittest discover -s tests -p test_saffron_actions.py` for the focused tests.
