# What happened to your hair!?

[Compare the captures](../work/throne-hair/final/index.html) · [Measurements](../work/throne-hair/final/results.json) · [Preceding scene](throne-farewell.md)

The B60 and B61 palace branches share this short exchange after Khalid leaves. The Japanese sequences, including the movement between the question and the pause, each have a unique match in the SFC event banks. Steam’s wording fits the original windows.

| Event | Original start | Steam records | Text |
|---|---|---|---|
| B66 | FC:D64C | 72818, 72822, 72826 | Katarina... / What happened / to your hair!? |
| B62 | FC:D58A | 72747 | Milady... |

The slashes mark line breaks. The question measures 154 pixels, too wide for one 144-pixel row. The two rows measure 79 and 72 pixels. The first line reads Katarina’s name at runtime. The Japanese reply names Monika, while Steam uses “Milady...”. Five native skip commands let the shorter English reply finish at the original time.

## Playback

The uninterrupted Snes9x controller route plays as Khalid and leaves the palace before these scenes. The previous cartridge and this trial agree on every one of its 24,851 recorded field states, including the full WRAM hash, all 6,684 boss samples and 54 captures.

The new screens come from **assisted** Snes9x comparisons. Each restores the same post-boss checkpoint as the earlier farewell test. The B60 and B61 gates use temporary branch flags. An additional B60 pair supplies a saved outer return for event 412 so the live name runs at depth three. None is a complete opening with a different hero.

| Default names | B60, both depths | B61 |
|---|---:|---:|
| Japanese name hold starts | 76,348 | 76,349 |
| English name hold starts | 76,347 | 76,348 |
| Question waits in both versions | 76,426 | 76,427 |
| Tap | 76,800 | 76,800 |
| Reply hold starts | 76,819 | 76,817 |
| B63 first command | 76,926 | 76,924 |

The 66-frame name hold starts one frame earlier because the three periods are part of the name drawing. The extra break in the question consumes that frame. The question’s movement, input pause, 100-frame reply and following B63 call align. The full field hash can change in translated scenes. Event, location, activity, party and RNG remain matched, and the first B63 screenshot is identical.

Each of the three assisted branches also tests I, W, Jo, WW, Luna and eight W’s. These 18 cases substitute Katarina’s player slot and name only during the live lookup. The one-letter cases use a second name cell to fit all three periods. The shortest two-letter cases finish two frames earlier and eight W’s finish four frames later. The same tap advances all cases. Foreground pixels match the expected Bold text, and the next two screens match the default recording.

## Reproduction

Input SHA-256 `94ce1d30efba795f038381a3bac2ba57e494bfb18c5e7e7a9d812a147807c034`. Output SHA-256 `fdad63a0ad56476077d103c2a98fea77d4c8b9bc7fac421d15d4c143e734a5fa`.

B66 occupies 55:5D20–5D5C. B62 occupies 55:5D5D–5D87. The 13 new markers use 54:1BA4–1BAC. The name routine and masks use portions of 55:7C00–7EFF. The keyboard extension follows the B69 check at 55:0079. The default extension uses the unsuccessful B69 lookup branch at 55:77C7 and the gap at 55:77F7. An earlier draft diverted every B69 name through the new guard and changed some earlier memory hashes. The final layout restores the original B69 path.

```sh
python3 -B -m unittest discover -s tests -p 'test_throne_hair.py'
python3 -B - <<'PY'
from tools import throne_hair as h
base = h.SOURCE.read_bytes()
image = h.build(base)
print(h.verify(h.ROOT / "final", base, image)["routing"])
PY
```

Use `h.record(root, base, image)` followed by `h.write(root, base, image)` in a new directory for fresh captures. The directory probes cover all 3,072 entries and 229,379 marker cases, with 331 marked blocks in bank 55. The next speech is B63, Steam 72760. Its item command uses variable 10, which B62 sets to slot 34 hex for the Masquerade.
