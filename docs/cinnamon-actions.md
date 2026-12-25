# Headbutt and Impale in Khalid’s palace battle

[Controller comparison](../work/cinnamon-actions/index.html) · [Measurements](../work/cinnamon-actions/results.json) · [Builder and verifier](../tools/cinnamon_actions.py) · [Tests](../tests/test_cinnamon_actions.py)

Khalid encounters both enemy actions on the ordinary palace route. The upper titles use the exact Steam names in Bold. The lower name 悪鬼 (Evil Ogre), other Japanese actions and party speech remain outside this trial.

| Steam enemy skill | SFC source | Japanese | Title | Left and right gaps | Visible frames |
| ---: | --- | --- | --- | --- | --- |
| 110 | FD:360C | ぶちかまし | Headbutt | 17 / 18 px | 66,062–66,095 |
| 18 | FD:3274 | 角 | Impale | 8 / 9 px | 68,656–68,689 |

The builder checks each ten-byte source and the Japanese and English archive entries against the local extraction. Headbutt fits the original five-cell panel. Impale extends the right edge of the one-character panel by 24 pixels, ending at column 85. The left edge stays fixed. The extension replaces only background around the original title in this battle. Every frame was compared with the Japanese control. The verifier checks the two borders, every visible stroke and outline, the unchanged lower panel and the unchanged area outside the upper title. The gallery shows actual Snes9x output at frames 66,078 and 68,671.

## Independent cartridge layers

The control is corrected Cinnamon `e245e2ff`. Headbutt alone yields `ce82a79b`. Adding Impale yields `f6556db2`. Neither image includes the separate [Scratch trial](sequoia-actions.md).

* [Headbutt](../asm/cinnamon_actions.asm) changes the displacement at 5E:6EA4 on the branch away from Kick. A three-byte jump at 5E:6F0E goes to 5E:AA00–AA6E. The masks use 5E:AB00–AC5F. It runs the original reader one glyph ahead, restores the cursor and writes two 176-byte rows.
* [Impale](../asm/cinnamon_impale.asm) changes the displacement at FA:5E6D so both directions continue through the two bow checks. The earlier Bite branch stays intact. The jump operand at 5E:62DF routes the remaining cases through 5E:AC60–ACE5. Two 112-byte rows at 5E:AD00–ADDF use the original border pattern. The code also copies 80 bytes each from the existing upper and lower border strips and restores the checked glyph and cursor scratch for 角.
* Both checks require bank FD, the exact source, actor slot 1597, origin 0105 and the original width of five or one. All other sources keep their earlier destination. Source bytes, occupancy and expanded mirror contents are guarded. The tests exercise every pointer in the modified ranges and independently vary all bank, actor, origin and width values.
* With either Scratch placement, the earlier jump into Scratch stays in place. Only its source mismatch at 5E:A804 is redirected via 5E:A874–A876. The Impale wait compensates for 70 more clocks and the code ends at 5E:ACE9. Variant A gives `53f1ef21` and B gives `a06632b5`. Both have an assisted Impale check. The complete controller runs below use the two-title image without Scratch. A combined release needs fresh controller comparisons.

## Controller evidence

The 76,480-frame Snes9x route starts at power-on for the control, Headbutt alone and both titles. All 49,129 opening trace samples, 19,699 army samples and 54 scheduled pictures agree. The verifier checks the event, position, party and RNG fields of all 24,851 later samples. It validates 7,505 complete post-frame WRAM images against their logged hashes and checks the exact differences. Headbutt leaves temporary render, interrupt and stack differences on frames 66,059–66,272. Impale adds frames 68,654–68,906. The rest of the field hashes agree through the end.

Across 6,684 boss samples, the translated title buffers differ on 36 and 35 frames respectively. Video differs on 34 frames each, entirely inside the two measured boxes. Headbutt has 255 white pixels and 226 outline pixels, Impale 183 and 165. The two titles never overlap. The party, result, subsequent events and all later pictures match.

The two-title trial also passes eight Julian item routes with 54,517 observations and 40 full WRAM snapshots. Six Sarah, Monika and Ellen routes match all 214,590 field and 174,000 combat samples, including input, position, inventory, HP and RNG. All five Scratch selections still reach the original reader. The same 137 temporary diagnostic changes previously measured on those routes are pinned. Of these, 136 affect the stack sample and one catches the temporary pointer at FE:9DAA instead of FE:9DA6 on Sarah’s Luna frame 16,823.

## Assisted Mesen checks

The short forest probes replace only the title arguments. Each checks 2,800 combat samples, register and scanline results, both transfer buffers, wrong-actor rejection and an existing action. Values below are master-clock differences at the return and next draw boundary relative to the corresponding control.

| Probe | Accepted slot | Rejected slot 15A6 | Existing action |
| --- | ---: | ---: | --- |
| Headbutt | +6 | +256 | Kick 0 |
| Impale | 0 | +422 | Bite 0 |
| Impale with either Scratch variant | 0 | +492 | Bite 0 |

The same scanlines, visible frames and end clock are required. A second pair of observations on each side checks all four moving-light pictures of Defend against eleven consecutive raw VRAM, OAM and palette records. Host presentation can duplicate a picture while a screenshot is taken. Missing a phase fails the check.

An earlier Impale experiment `10389dd7` widened the Bite comparison. Its short return check passed but the street fight diverged at frame 55,655 and party state at 58,632. The final trial leaves Bite unchanged. An early Headbutt wait also drifted later in the route despite a smaller local clock difference. These failures are why testing includes the full palace approach and exit.

## Recheck locally

Run from the project root with the private Cinnamon image, original ROM, extracted Steam archive and replay resources in place.

```python
from tools import cinnamon_actions as q
source = q.CART.read_bytes()
head = q.apply(source, impale=False)
both = q.apply(source)
results = q.verify()
```

To reproduce all recordings, call `q.capture(new_folder)` with a fresh absolute path, then `q.gallery(new_folder)`. To replay the existing comparisons without launching emulators, run `python3 -B -m unittest tests.test_cinnamon_actions`. These helpers do not publish an image.
