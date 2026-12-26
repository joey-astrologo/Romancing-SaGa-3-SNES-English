# Pansy · Yarmouth battle names

[Private paired screenshots](../work/pansy/aligned/index.html) · [Measured counts](../work/pansy/aligned/results.json)

This isolated layer follows [Oleander](oleander.md). The local source is
`04bb364190dc8378f32ca6e8a099efcb60dc36c8608931b7a93d1f577b26d963`.
The new trial is
`e57d574c402e9b6e3674fd04f9246e036bcb2efa677defc906b369c3198917e7`.

## Where the names appear

The battle starts during Thomas’s Yarmouth square event $0B3C. The overlay checks
the original eight-byte records against the Japanese and English Steam archive
slots in the local database. The original name records remain intact.

| Source | Steam slot | Display | Owner | Origin | First full example |
|---|---|---|---|---|---|
| FD:15A8 | characters 37 | Souffle | 154C | 0105 | 50,408 |
| FD:14E8 | characters 13 | Robin | 155B | 0105 | 50,473 |
| FD:0B08 | enemies 17 | Warbat, red target | 153D, 154C, 155B | 0105 | 50,362, 50,422, 50,486 |
| FD:0B08 | enemies 17 | Warbat, lower attacker | 1597 | 1105 | 50,661 |

The upper headers retain the Bold text origin at x32 and y7. The first ink
column is x33. Warbat in the lower panel occupies x46–81, with 24 clear pixels
on each side inside x22–105. No window grew. These names have no punctuation.

## Implementation and limits

- D8:912E redirects Grove’s high-record rejection through D8:91A3.
  The two matching headers use three cells, an event and owner check and a
  six-byte table entry for owner, delay and mask pointer. The existing
  protagonist and custom-name paths stay in place. Code and data are in
  6D:5000–5079, 5100–510B and 5200–53BF.
- The red target uses 61:8D72–8D80 and 61:8DBB–8DBE. The reader replaces
  168 master clocks of padding with a comparison and an equivalent delay
  for the other low records. The three owner branches use equal costs
  before the five-cell transfer in 6D:A000–A0A1. Masks are at 6D:A100–A25F.
- The enemy title uses the FD reader’s final rejection at 5E:CB1E through
  5E:CB67–CB6A. The six-cell branch checks source, width, origin, actor
  and event at 6D:5400–5476. The 320-byte mask starts at 6D:5500.
- Both 6D reservations and the two original-data trampolines must still
  match the original Japanese image, its mirror and a digest. Direct
  long references and expanded event spans are checked before writing.
  Caller and earlier reader guards protect code reused by the overlay.
  The scan does not prove the absence of every computed reference.

The template can serve more battles by adding validated event, owner and source
combinations with corresponding masks and delay measurements. The current
branches intentionally cover only the observed cases. The other Japanese
windows still include Poison Fangs (FD:32F6, slot 31), Ultrasonic Wave
(FD:379C, slot 150) and Lightspeed (FD:2B6C, skill 94). They use separate
action draws. The enemy titles would exceed their current two- and three-cell
windows at this size.

## Replay evidence

The two Snes9x power-on runs use the same 54,350 inputs and end in defeat.
All route fields, party hashes, random cursors, turns and outcome agree. From
frame 50,361 through 54,166 the full RAM hashes differ. During the sampled
fight the differences are confined to the CPU stack at $1F1B–1F3B and the
two Warbat mask strips at $A430 and $A630. At frame 54,167 the hashes agree
again. A preliminary version changed startup RAM at $000A and later affected
intro animation. The final overlay balances target owner comparisons and
matches the timing of each actor separately. The 9,000-frame idle extension
now matches through frame 63,349, including the intro and all sampled WRAM.

The resumed ordinary sequence must match its own power-on trace. Two more
controller sequences use L and B for Defend and return. Across the 8,005
paired frames, 1,478 changed, all in the name panels. The verifier checks
each changed glyph against the Bold font and outline. On some in-progress
draw frames the Robin source is one byte ahead. The lower Warbat source is
also one byte ahead with the corresponding cell offset. These exact pairs
are checked separately from gameplay fields.

| Sequence | Souffle | Robin | Warbat target | Warbat attacker |
|---|---:|---:|---:|---:|
| Ordinary | 26 | 24 | 55 | 160 |
| Souffle return | 158 | 52 | 140 | 37 |
| Robin returns | 13 | 690 | 91 | 32 |

Separately, Mesen loads a battle checkpoint and supplies each draw’s arguments.
Six new and 23 fallback cases check 14 KiB of staging RAM before and after
the call, register and processor state, stack pointer, frame and scanline.
The six active return times move by −26, +10, −56, −56, −56 and 0 master
clocks. Some assisted rejects cost up to 468 clocks. None of these probes
changed frame or scanline. This focused study leaves the combined route suite
to integration.

## Local reproduction

Run `python3 -B -m unittest tests.test_pansy` for the builder, guards, masks,
branch targets and recorded evidence. Use a fresh folder for new captures.

```python
from tools import pansy, pansy_run, pansy_check

base = pansy.parent()
trial = pansy.apply(base)
root = pansy.ROOT / 'repeat'
pansy_run.record(root, base, trial)
pansy_check.publish(root, base, trial)
```

For an independently joined image, supply the cart without these edits as
`base`. Inspect the two evidence digests from
`pansy_check.digest(root, side)` for `control` and `trial` and pin that ordered
pair via `pins=` on `publish` or `verify`. The standalone pins are the default.
