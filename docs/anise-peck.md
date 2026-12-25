# Anise snow battle labels

[Paired Snes9x screenshots](../work/anise-peck/index.html) · [Local results](../work/anise-peck/results.json)

The private cartridge extends the five-name Clove trial `88eb2dc3`. The two labels come from the supplied Steam archive. Both keep their original frames. Neither uses announcement punctuation.

| Thomas encounter | Original | Steam English | Position | Left / right clearance |
|---|---|---|---|---|
| Helldiver uses Peck | クチバシ | Peck | Upper 0105, actor 15A6 | 20 / 21 px |
| Lobo uses Bite | 地狼 | Lobo | Lower 1107, actor 1597 | 10 / 10 px |

The source checks require the original SFC bytes, decoded Japanese and both language columns for enemy skill 40 at FD:3350 and enemy 32 at FD:0B80. Peck reuses the original English action strip. Lobo uses the same Bold letters centered within the 44-pixel interior.

## Code and scope

The existing 1597 Peck path retains its original draw routine. The extra 15A6 branch checks origin 0105 and width 4 before entering the same transfer with a separate delay. Lobo's 120C draw is unchanged. Its former rejection jump at FE:9FCC now tests the additional origin, width 3 and actor before drawing, otherwise it runs the same native fallback at FF:EE28.

The branch tail occupies six previously mirrored bytes at 5E:A077–A07C. The gate, lower reader and tiles use 5E:D100, D180 and D200 in the verified expansion mirror. Byte guards, direct reference checks and occupancy checks precede the overlay. It introduces no new permanent RAM variables.

## Replay evidence

- Thomas completed 137,415 controller frames from power-on in both runs with matching event and position records, inventory checkpoints, RNG, 13 victories, the jewel purchase and 2,620 aurums. All 71 ordinary route screenshots agree.
- A closer recording compares 6,280 frames of video and work RAM. Only the upper action changes during 90,978–91,011, and only the lower name changes during 95,372–95,403. The verifier checks the exact English ink and outline, full frame digests, duration and location. The 6,230 temporary RAM differences include cursor, title buffers, scratch values and residual stack bytes through frame 101,374. All later work RAM samples agree.
- Paired Mesen display fixtures cover both Peck actors, the new Lobo position and a deliberately mismatched actor. Across the two 2,800-frame and two 335-frame tests, battle samples and return scanlines agree. The previous Peck return time is unchanged. New Peck and Lobo returns move by −4 and −6 master clocks. The deliberately mismatched Lobo actor keeps the original picture and runs 242 master clocks later on the same scanline. Other unobserved rejection cases remain a timing risk.

## Repeat locally

The trial hash is `95e45987ce95ee340414de58eabe7b665179372ea4abfec4d3804694ef3f19cf`. Use `tools.anise_peck.apply(parent)` on the five-name image. For integration over Clove Snow, `combined_edits(snow)` returns 30 sorted ranges. It resolves the overlapping jump at FE:9FCC and checks that applying the resulting ranges in one pass reproduces the same image.

```python
from tools import anise_peck as q

base, trial = q.pair_images()
root = q.ROOT / "repeat"
q.replay(root, base, trial)
q.verify(root, base, trial, write=True)
```

Use `q.verify()` for the saved evidence. The test command is `python3 -B -m unittest discover -s tests -p test_anise_peck.py`. The trial is separate from the published build.
