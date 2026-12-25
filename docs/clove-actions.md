# Five lower attacker names on Clove Snow

This private layer changes a lower enemy name only when the original source, actor, origin and cell count agree. It leaves the action above it, punctuation, target names and window geometry alone. In particular, Helldiver's Peck remains Japanese when the upper action uses the unhandled slot. The original Lobo name in the new snow position also remains Japanese.

[Controller and assisted comparisons](../work/clove-actions/fast/index.html) · [Earlier visual study](../work/clove-actions/study.html)

## Text and positions

The local enemy records start at FD:0A80 with eight bytes per entry. The source check requires the original bytes, decoded name and both Steam columns to agree with the local archive. Bold ink is centered within the existing frame, with an odd spare pixel on the right. The one-pixel outline is outside the ink measurement.

| Slot | Source | Original | Steam English | Interior | Left / right | Actor at origin |
|---:|---|---|---|---:|---|---|
| 64 | FD:0C80 | ゴブリン | Goblin | 72 | 20 / 21 | 1597 at 120B and 1105, 15A6 at 1909 |
| 192 | FD:1080 | アルカノイド | Archanoid | 100 | 24 / 25 | 1597 at 1104 and 1909, 15A6 at 1909 and 0E09, 15B5 at 0A09 |
| 144 | FD:0F00 | ラッパー | Wrapper | 72 | 15 / 15 | 1597 at 1105 |
| 240 | FD:1200 | フェイ | Faye | 58 | 17 / 17 | 15A6 at 0E0B |
| 208 | FD:1100 | ヘルダイバー | Helldiver | 100 | 27 / 28 | 15A6 at 1909 |

Three placements were first observed on the earlier Nutmeg route. They are Goblin 15A6 at 1909, Archanoid 1597 at 1104 and Wrapper. The corrected route has different encounters, so the current gallery identifies the three assisted fixtures separately. Two positions seen only in a rejected interim test, 15C4 at 1604 for Faye and 1597 at 120B for Wrapper, retain the original fallback.

## Reader and timing

The shared hook at FF:ECC0 runs after earlier Lobo, Caldawing and Faye tests. Code and masks use checked copies of the original mirrored data in 5E:B300–BFFF and 5E:CB00–DFFF. They leave 5E:C000–CAFF for the door and do not consume the Evil Ogre area. The routine advances past one kana, lets the original code draw the remainder, restores the cursor and transfers the two English tile strips. Each selected slot has a short delay before the native draw and a calibrated delay afterward. The native fallback still draws every other actor. The tests compose both earlier Evil Ogre candidates in both orders, without installing either in this trial.

The early enemy reader caused a late Thomas divergence. At frame 95,365 Lobo enters at 1107. The old reader rejects that position at FE:9FCC and originally jumped to FF:ECC0. Passing through the new comparisons there first changes work RAM at 95,367, long before the first different field position at 115,601. Moving the original 16 bytes into the expansion bank also changed the timing. The final trial redirects that jump to a verbatim 16-byte copy of the native fallback at FF:EE28–EE37 in FastROM. Guards pin the original blank span, surrounding bow and Tomahawk data, and absence of an existing direct pointer. This avoids calling the new dispatcher on rejected Lobo draws.

## Observations

The Snow control is `5fa6fbe6aa90d89deaf1886a35cc7a4c8117e09ee0fa81d529c68fe33bee4e1b`. The private trial is `88eb2dc36edbd73bc5a2cfab9e143194ff28673ddcde4987621f48925ab5d258`. Use `aligned(image)` or `aligned_edits(image)` on this control. The older `snow(image)` returns the rejected dispatcher for the negative test.

- Thomas reaches Pidona on identical controller inputs. All 137,415 field records agree on route and gameplay, including the 13 battle outcomes, 2,620 aurums and the purchased jewel. Of 8,850 detailed video frames, only the lower names change across 11 actions and 345 frames. All work RAM matches after frame 91,235. Earlier differences affect 6,979 samples.
- Khalid reaches the same ending after 76,480 frames. Four Archanoid titles appear for 128 frames in total. The verifier compares 9,860 detailed pictures, all 24,851 field samples and the 6,684 throne combat records. The 1,459 changed work RAM samples include transient rendering state and stack contents. At 69,329 a single glyph scratch byte at $0962 changes from 103 to 10 for one sample in the Kick display. The verifier permits that byte only with the observed frame and values. The boss combat records and pictures remain identical.
- Eight forest item tests preserve 54,517 party samples. Six camp comparisons preserve 214,590 trace samples. With the test name WWWWWWWW, Monika encounters Archanoid twice more. Separate screenshots at 36,203 and 36,666 show both placements. The source index and horizontal cursor advance by one kana and two columns during each interrupted transfer. The party, positions, combat data and RNG agree.
- Eleven assisted Mesen pairs compare 335 battle samples each and both 2bpp tile transfers against the generated masks. The name return shifts by −12 to +4 master clocks. All return scanlines are unchanged. The next monitored draw differs by at most 12 master clocks.

## Repeat locally

Use the private Snow image, the prior Nutmeg image, the local paired database, Snes9x and Mesen. The paired recording commands require an empty work directory. The related forest and camp controls come from the existing Snow checks. These commands make no changes to release files.

```python
from tools import clove_actions as n

control, trial = n.pair_images()
root = n.ROOT / "repeat"
n.capture(root, 0)
n.capture(root, 1)
n.unrelated(root, trial)
n.verify(root, write=True)
```

The complete Thomas and Khalid runs use recorded controller inputs from power-on. The observers log frame, actor, source, renderer position, RNG and battle status. Detailed image and work RAM recordings cover selected battle intervals. The separate Mesen Defend fixture changes the display arguments only, so its pictures do not establish which attacks or enemies occur in a normal encounter.
