# Kalmia · the two Robins

[Paired gallery](../work/kalmia/final/index.html) · [Exclamation mark correction](../work/kalmia/final/index.html#polish)

Katarina intervenes twice in Yarmouth. She walks into the weapon shop on map 0E6 and exits at frame 40,924. The real door trigger starts 636, the public confrontation and trial. The native transition to 637 begins the backup fight. The 54,350-frame controller route includes the defeat from repeating normal attacks. Winning and any subsequent dialogue remain unverified.

The private parent is approved Iris `a3443179090b58302a8a4a4959e9a95e898940bc12139a52602745113f5e081d`. The standalone image is `9f2c09d4a2954c0150f2f3cdf8c0062bf2648e493b8f835f59480d840ec47155`. No public build is part of this study.

## Text and review notes

The selected speeches are 79761, 79804, 79830, 79835, 79842, 79898, 79912, 79917, 79928, 79998, 80009, 80082, 80089, 80094, 80103, 80108, 80120, 80126, 80142, 80162, 80215, 80224 and 80272. Cumin already recorded 79830, 79835, 79912, 79917, 79928, 80126 and 80215. The net result is **16 new provisional records and zero new scripts**. The 23 spoken records exclude pause-only cells and translation notes.

- Japanese line breaks in 79761 and 80162 differ from the cartridge. The source check removes the unmatched breaks before testing the byte positions. The same Bold renderer reflows the English within each actual window.
- Steam marks both player remarks 79842 and 80272 for manual editing. Only the non-spoken comments are excluded. The trial keeps all eight English variants for each remark, with a native A9 test for each speaker. Japanese helper calls for the pronoun, plurality, question and ending give way to complete English sentences in just these two spots. Other callers keep the helpers. Thomas and Mikhail have an extra Steam pause during 79842.
- The third page of 79761 originally disappeared automatically after roughly two seconds. A manual pause now keeps the full line visible. The existing brief “Tallyho!” and both timed laughs keep their original controls. The extra Steam advances on 79998, 80094 and 80108 are manual as well.
- The first laugh in 79898 must fit the borderless text region starting at x = 96. A 64 px indent sent nine pixels of the exclamation mark to x = 96 on the next row. The 60 px indent ends at x = 236, leaving three clear pixels at the right. The negative fixture is retained at `work/kalmia/v3/t42890.png`. The multi-line laugh in 80142 retains the five leading Steam spaces on row two. Review both at final polish.
- The uninterrupted two-window verdict checks both visible speech buffers on all eight screens. The judge’s text changes above the crowd’s centered “Guilty!” and “Burn him alive!” responses.

## Control and timing

Ten pairs compare 124,070 frames per image. The main run starts at power-on. Seven assisted replays change only the voice selector at F4BE from Katarina’s checkpoint at 40,820. The other two replays use the same controller checkpoint and exercise an early press and a 300-frame longer read. Fifty-two pixel comparisons include all 33 primary speech panels, all alternate remarks and three timing cases. All 705 marked text blocks were reached.

In the cold comparison Iris advances the first two pages at 41,530 and 41,760. Kalmia advances at 41,460, 41,610 and 41,760. Four more taps at 44,640, 46,206, 46,282 and 46,935 give the additional English pages room before returning to the original schedule. Separate one-frame pulses on and after the pause cursor first appears show an identical two-tick delay for input eligibility. Iris accepts the first press at 41,565 and Kalmia at 41,648. The extended case holds the new pause until 42,060.

The paired runs match map, position, event activity, random counter, play clock, funds and F000–F4FF at every frame. The remaining interpreter differences are the text cursor, limit and the local grammar helpers. In the assisted Mikhail case, two B4C animation calls occur one frame earlier. The verifier checks the exact four intervening cursor changes. Every visit to stunt script 638 retains its native cursor and depth. Party setup at 50,155 and B3C at 50,163 lead to B40 at 54,162 on both cold recordings. The first joined Lobelia recording diverged in combat after the speech. Its comparison remains strict and separate from this standalone proof.

## Reusable 55-bank reader

The entry points use 55:DC38–EA2E and 55:F158–F569, with exclusive limits EA2F and F56A. Script bytes, the four original grammar helpers plus B86, and the earlier translated copies stay untouched. The native 9F3 Steam 30610 text includes the bytes AF AE E8 55, which resemble an absolute long read from 55:E8AE. The guard requires the exact character sequence in the original dialogue and mirror and rejects another occurrence anywhere in the scan.

The existing high reader checks for bank 53 or 55, requires a block mode below 16, and indexes the B900–FC3D region. Only the branch displacement at 67:A21B changes. The former 55 miss reaches the eight-byte stub at 67:A1F0, loads from the 2,152-byte marker bitmap at 6C:A000 and rejoins the ordinary bit test at 41:581F. Bank 53 takes its unchanged path. A 55 script’s opcode address indexes one bitmap bit. The Mesen capture stores the result at the post-fetch cursor.

Three thousand seventy-two selector checks and all 473,605 earlier cursor checks pass on a fresh comparison. Only two rows and 705 bits change. A separate stress probe sets the marker area and both neighboring bytes to FF, samples all 256 banks on both sides of the boundaries in four modes, and checks the stack, X, Y and CPU width on all 12,288 returns. Execution of the new stub is forbidden on every other bank, including 42, 43 and 44.

## Reproduction

Run `python3 -B -m unittest tests.test_field_progress tests.test_batch tests.test_event_rebuild tests.test_freesia tests.test_kalmia` and `python3 -B -m tools.kalmia_check` to verify retained evidence and refresh the report. Fresh recordings require a new folder.

```python
from tools import kalmia_check as c
base = c.k.parent()
trial = c.k.build(base)
folder = c.k.ROOT / 'new'
c.t.record(folder, base, trial)
c.probes.record(folder / 'route/base', base)
c.probes.record(folder / 'route/trial', trial)
c.probes.edges(folder / 'route/edges', trial)
report = c.verify(folder)
```

Use `c.t.pulses(new_boundary_folder, folder, base, trial)` to repeat the independent button test. The verifier pins the retained `work/kalmia/boundary` runs. For a joined cartridge run `c.t.cold(new_folder, image)` and `c.joined(new_folder, image)`. For another layer, `c.probes.expected(previous_files, c.k.event(base))` changes just the expected selector and bank 55 marker samples.

Investigation started at 04:35 UTC on 26 December. The reproducible shop route was found by 04:38. Compilation and the first layouts ran through 04:45. The manual pause, spacing correction and paired replays occupied 04:45–04:52, alongside the Mesen sweeps. All 30 regression tests finished by 04:54. Report writing followed.
