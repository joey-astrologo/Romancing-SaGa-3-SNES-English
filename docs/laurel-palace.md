# Laurel · The throne of Loanne

[Comparison gallery](../work/laurel-palace/evidence/index.html) · [Measurements and changed bytes](../work/laurel-palace/evidence/results.json) · [Builder and replay](../tools/laurel_palace.py) · [Tests](../tests/test_laurel_palace.py)

This private trial adds [event 861](larch-palace.md) to Laurel. All three Steam speeches, the four live references, the conditional name reader and the layout are byte-identical to the reviewed throne trial. The new parent includes the approved Monika lettering, Khalid's four Caldawing stops and the three-fight palace approach.

| Image | SHA-256 |
|---|---|
| Laurel | `5dc62de75e9554b9975492bca09220cdcf7c39e978961b1bc1568ee0ee70e1b6` |
| Throne trial | `72f051fe0dbe5e02c8f1cc6cff0d9067823522d0fd48ec538d5780491227b3b5` |

## Two runs from power-on

Both Snes9x recordings begin with a blank save as Khalid. They advance the Caldawing thought at 22,850, 22,876, 22,896 and 22,925. The approach uses the Holly controller route. Both complete the three fights at frames 54,553, 58,633 and 60,013, enter `860` at 60,471 and regain control at 62,816. The party enters `861` on frame 63,660. The preceding campaign and all 12,031 whole-WRAM samples between arrival in Loanne and the new scene agree.

The clock is 2,668 frames earlier than the original Larch throne test. Steam line 62231 splits one sentence into two stops. The English run receives an extra A press for five frames beginning at 64,002. Every other input matches.

| Steam | Shared advances | Live words in English |
|---|---|---|
| 62231 | 63,917 · 64,087 · 64,257 | Loanne, Godwin |
| 62248 | 64,427 · 64,597 · 64,767 | Godwin, Loanne |
| 62273 | 64,937 · 65,107 | None |

All nine English foreground planes match the Bold lettering, including the retained rows. All six measured gaps around the live words are five pixels. In 62248, Steam uses the name Godwin in place of the Japanese title Baron. The reader follows that source choice.

Khalid now enters the fight with his last technique selected. Repeating the Larch button sequence selected Parry and lost the fight in a preliminary test. For this run, begin five-frame A pulses every 40 frames at 65,362. Use Down at pulse 4 and Up at pulse 8, counting from zero. This selects the same three techniques as on Larch.

Both runs enter combat at 65,177, return through `B45` at 71,860 and reach the victory branch `B42` at 71,879. They reach `B59` on frame 71,902. Event, position, activity, map, party digest, player name and RNG cursor agree in all 21,052 field samples through 72,680.

## Bank 7E investigation

The verifier checks every displayed 256 × 224 frame from battle entry through the return, inclusive. It also checks all of bank 7F, the party and inventory block `7E:F000–F4FF` and the region `7E:2000–AFFF` at each video callback. The images, bank 7F and party block agree on **all 6,684 frames**.

The remaining region has 85 differing byte samples on 29 frames. Each affected address agrees again at the following refresh. For 82 samples the control and translation show the adjacent shared values one refresh apart. This is consistent with sampling the same transition at different points. Three samples include an intermediate value. A second pair of runs from the recorded pre-reunion checkpoints confirmed those values at the following controller poll. Both checkpoint runs reproduced their corresponding cold battle data byte for byte.

| Frame | Address | Previous | Japanese | English | Next |
|---|---|---|---|---|---|
| 65,177 | `7E:22A0` | `2B` | `17` | `13` | `17` |
| 65,258 | `7E:2A25` | `9D` | `00` | `0C` | `0C` |
| 65,259 | `7E:2C09` | `00` | `08` | `09` | `09` |

The exact code responsible for those three intermediate values remains unconfirmed. No change persisted at the next sample or appeared in the recorded battle, party or outcome. This evidence covers one controller schedule. The verifier pins all 85 observations and fails on any change, including a change to a neighboring value.

Mesen checked 3,072 selector entries and 229,379 marker probes, including 1,662 marked blocks in bank 53. Tests reverse the permitted edits and require an exact restoration of Laurel.

## Reproduction

Use `PYTHONPATH=. python3 -B -m unittest discover -s tests -p 'test_laurel_palace.py'` with the project inputs and recordings available. To regenerate evidence in a fresh directory, run the following with the project's emulator setup.

```python
from tools import laurel, laurel_palace as p

base = laurel.build()
trial = p.build(base)
root = p.ROOT / "repeat"
p.replay(root, base, trial)
p.write(root, base, trial)
```

For a merged image, reuse the matching `control` directory and call `p.capture(root / "trial", image, candidate=digest)` then `p.verify_pair(root, candidate=digest)`. The exact memory checks remain active for combined replays.
