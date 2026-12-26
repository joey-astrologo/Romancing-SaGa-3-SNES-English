# Monika sails for Zweig

[Before and after](../work/larkspur-ship/03e7982b/index.html) · [Builder](../tools/larkspur_ship.py) · [Controller tapes](../tools/larkspur_ship_run.py) · [Checks](../tools/larkspur_ship_check.py)

This private layer on Purslane e87d14f2 adds nine provisional Steam records. No editorial approvals are implied. The standalone SHA-256 is `03e7982be5e4654f7659fb508c642a1d083bf76e5c0efd5b26f4cf459a751f30`. Two earlier English lines stay in place within the relocated scripts. The prior source scripts, field readers and audio are untouched.

| SFC | New Steam records | Shown on this route | 73 script, exclusive end |
| --- | --- | --- | --- |
| 4B2 | 48138 | The sailor names Zweig, Steam and SFC place 14 hex | 12C0–1309 |
| 4B6 | 48232 | The guard wishes for Milady’s happiness | 130A–133B |
| 4B7 | 48240 | The attendant admires the sea | 133C–1364 |
| 4B5 | 48205, 48219, 48222 | Julian’s report and Monika’s reply, with earlier 48224 | 18A8–19F1 |
| 4B8 | 48271 | After the cargo scene returns to the cabin | 19F2–1A63 |
| 4BA | 48329, 48354 | The smugglers discuss their cargo, with earlier 48365 | 1E38–206F |

The builder matches all local Steam English cells and Japanese text segments with the corresponding source. The ROM omits two line breaks from 48205 and puts a caller test before its last wait. The Japanese data has a live reference to character 00, the NPC Julian here. The two references to character 06 in 4B6 and 4B7 become “Milady” and a sentence about the sea in Steam. The latter is a genuine change of subject from the SFC compliment to Monika. Preserve the Steam text and flag both for the final editorial pass. This batch does not claim the separate Julian-led encounters 4B4 and 4B9.

## Approach and evidence

The [prior cave fixture](larkspur-dark.md) moves the blocking flame and selects Monika at 145,433. All later movement uses the controller. From her room in Loanne she visits Mikhail twice via 418 and 422. The first visit runs 424. The next answers yes to 425 and continues through 426 and 427. The recorded arrival on Purslane at 162,434 in map 238 reproduces the same saved state and WRAM. The palace proposal remains partly Japanese.

All six pairs use identical controller inputs on each cartridge. The three short exchanges return control at 165,570, 165,509 and 163,491. An early return upstairs leaves the cargo sequence inactive on 4B8. Julian’s first conversation ends at 164,215. A second talk 61 ticks later reaches him again and control returns at 164,935. In the other path, ascending the stairs starts 4B8 at 164,543, then 4BA at 164,549. The stack returns to 4B8 to display the final thought. Control returns at 166,518 on both builds.

The six visits compare 16,330 samples per cartridge and 16 complete Bold text screens. All 197 new block addresses execute. Mesen checks the full old and new markers and fallback cases in 147,912 calls, including the unchanged 7,069 hits in bank 75 and 1,001 total hits in bank 73. All 3,072 selectors match Purslane except for the six intended changes. Two of those replace earlier pilot slots. The old data remains available for historical checks.

## Pacing and polishing

Julian’s report fits four lines, up to 201 pixels per line. Steam divides it in two. Keeping the original SFC advance count lets the player read all of it in one window. In the separate two-page trial an extra A press changed the wandering guard’s phase, so a repeat conversation could miss Julian. The single page restores the same sprite positions through the repeat. Keep the slight gap between “Julian...” and “...I...” across the existing timed hesitation. In 48329 the four rows measure 216, 197, 200 and 201 pixels. Use the native automatic break at the full first row. The automatic query in 48354 also uses an automatic break after “paid,”. These and the word break after “get” in the preceding page are polish items.

[Frame sampling](../tools/larkspur_ship_timing.py) compares every RGB565 white text pixel with each complete screenshot over 392 refreshes per cartridge. The checks include repeated video frames. No automatic passage loses time after its final letter appears.

| Record | Earlier complete image, inclusive | Trial complete image, inclusive | Refreshes on both |
| --- | --- | --- | ---: |
| 48224 | 164110–164146 | 164110–164146 | 37 |
| 48354 | 165531–165665 | 165543–165677 | 135 |
| 48365 | 165675–165745 | 165687–165757 | 71 |

Review “Excuse me, Milady!” at about 0.62 seconds and the longer question about payment at about 2.25 seconds for reading comfort. The existing SFC waits remain unchanged. Drawing the question takes twelve more ticks, so the next map loads twelve ticks later at 166,057. The original advance from the last thought restores control at the original time. Clock and party samples agree again by 166,360. The two lamps in the final still differ by exactly 25 pixels each. A separate recording moving only the preceding cargo advance twelve ticks earlier restores the original map timing, actor memory and identical final picture. F30D briefly differs during that recording’s last text reveal and catches up at 166,348.

## Reproduce

Run `python3 -B -m unittest discover -s tests -p test_larkspur_ship.py`. On a fresh checkout with the previous cave fixture installed, `q.u.approach()` regenerates the ship checkpoint under the standalone folder. Retain existing recordings when present. To make an independent comparison in a new folder using that checkpoint:

```python
from tools import larkspur_ship_check as q, larkspur_pool_run as probe
s = q.s
base = s.parent.read()
cart = s.build(base)
root = s.ROOT/'repeat-proof'
root.mkdir()
q.u.approach(root)
q.u.paired(root,base,cart)
q.u.capture(root/'align/hold',cart,'hold',True,aligned=True)
probe.probe(root/'routing',cart)
q.timing.record(root)
print(q.verify(root))
with (root/'index.html').open('x') as out:
    out.write(q.gallery(root))
```

For an integrated cartridge, compare every target against the unchanged Purslane bytes before applying `s.event(base)['edits']`. Then use `q.u.record(folder,cart)` and `q.joined(folder,cart,digest)`. All six recordings, 23 images and field traces must match the standalone trial, including the full WRAM hashes.
