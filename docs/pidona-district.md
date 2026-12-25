# Pidona from the palace to the inn

[Controller route and assisted branch](../work/pidona-district/paired/index.html) · [Ludwig layout comparison](../work/pidona-district/ludwig.html) · [Timing and pixel counts](../work/pidona-district/paired/results.json)

The [street trial](pidona-street.md) ends beside two palace guards. Continuing west reaches the woman on the grass. Retracing the path and taking the stairs south leads to the square by the inn and pub. Katarina speaks to the three moving residents there. The first two gather near the barrels. The third walks into view a little later.

## Steam matches

| Event | Original start | Steam line | English |
| --- | --- | --- | --- |
| 539 | FB:69CB | 65756 · pimest4 | The Divine Order in Pidona has started some kind of recruitment drive. |
| 535 | FB:6950 | 65722 · pimest0 | The port's to the east, with the old town lying to the west, and the new town up the road ahead. |
| 537 | FB:6992 | 65740 · pimest2 | To the west of town is the Archfiend Palace. |
| 536 | FB:6975 | 65731 · pimest1 | Why can't Ludwig just be king already? |
| 53F | FB:6AF5 | 65822 · pimesta | Mendicants of the Divine Order headed toward the port. |

Each Japanese source is checked against its complete SFC event. The remaster adds a line break in 535 and 539 and a final pause in 53F. The check accounts for those controls and the SFC encodings of 港, 徒 and へ. The reader uses the original event ending for the last wait. English keeps every Steam word and punctuation mark. The internal Steam pauses after “started” and “west,” use A at 27,522 and 28,505. The scroll leaves the preceding text in view.

The question about Ludwig uses the game's wide window. The [single-line trial](../work/pidona-district/paired/index.html) uses 208 of 224 pixels. The [two-line trial](../work/pidona-district/paired-A/index.html) breaks after “just” and measures 119 and 86 pixels. Both show the same 971 foreground pixels in Bold and take a single press.

## Timing and coverage

Each Snes9x version runs 29,545 frames from power-on with ordinary controller inputs. All samples match through the first 27,463 frames. The two extra A presses account for all six changed input samples. The route, event ID, position, activity, call depth, place buffer, RNG, party and flag digest, and player name agree throughout. Each new script has its own cursor and limit. Full WRAM hashes differ beginning with the first new caller. The verifier checks the order of the translated text blocks and compares each of the six translated screens against the expected Bold pixels. All eight other screenshots match the control exactly.

| Event | Entry | Japanese final wait | English final wait | Control returns |
| --- | ---: | ---: | ---: | ---: |
| 539 | 27,463 | 27,480 | 27,538 | 27,585 |
| 535 | 28,390 | 28,413 | 28,525 | 28,635 |
| 537 | 28,688 | 28,705 | 28,708 | 28,825 |
| 536 | 29,321 | 29,346 | 29,336 single line or 29,338 two lines | 29,515 |

**Assisted story flag check.** The first five bytes of 535, 536 and 537 are all `33 CE 33 05 3F`. A separate 1,165-frame replay resumes from each cartridge’s frame 28,380 checkpoint. It sets the upper nibble of 7E:F4D1 to 3 for two frames at each A press and restores it immediately. The interpreter routes all three callers to 53F. Each English wait begins five frames later than the Japanese one. The same scheduled presses return control at 28,635, 28,825 and 29,515. The 1,341 foreground pixels match in all three window positions. This covers the flag test and alternate text. Unlocking that quest state through ordinary play remains unverified.

## Cartridge and checks

The parent is `db9740a0fb7e925a2c76fa5dfb919cf00aabb1ed2305b03be758a274a8607969`. Both trials preserve the original five scripts, point their directory slots at the new copies and use the existing renderer. They guard 53:25B0–27FF against its original 13:25B0 mirror, check the end of 538 and the unused 54:04B6–04FF bitmap area, and reject common long operands that address the proposed script range. A static scan cannot rule out indirect reads elsewhere. The new scripts stay below 53:2800. Mesen checks all 3,072 selectors and 229,379 bitmap samples in each trial. The recordings visit every new text block.

| Trial | SHA-256 | Script bytes | New markers |
| --- | --- | ---: | ---: |
| A · two lines | `36289360c79d165f557be792dda2bfcbeee8326fab50cea1cd85f397d2b9bc27` | 528 | 108 |
| B · one line | `8d232d3896c781a8e0958ffb7f62c92dd79bdbbb2fc51265e5bdf8a9ff351011` | 527 | 107 |

To reproduce both versions, start with the recorded street parent and fresh output folders.

```sh
python3 -B - <<'PY'
from tools import pidona_district as town
base = town.SOURCE.read_bytes()
for tag, wide in (("B", True), ("A", False)):
    root = town.ROOT / ("repeat-" + tag)
    image = town.build(base, wide=wide)
    town.record(root, base, image, candidate=town.SHA if wide else town.TWO_LINES)
    print(town.write(root, wide=wide))
PY
python3 -B -m unittest discover -s tests -p test_pidona_district.py
```
