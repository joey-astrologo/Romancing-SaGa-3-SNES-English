# Mikhail’s terms of exile

[Compare all three pages](../work/throne-exile/evidence/index.html) · [Measurements](../work/throne-exile/evidence/results.json) · [Katarina’s confession](throne-confession.md)

The Japanese source for Steam record 72888 matches event B6B at FC:D6E7–D740. Its English version has three pauses and preserves the live Masquerade and Loanne lookups. The word 清算 maps to codes 23F2 and 2390 in this sequence.

> And you cut your hair to prove your resolve.
>
> I respect your decision to right your wrongs. Then you are to go find the Masquerade,
>
> but know that you are henceforth exiled from Loanne until you do.

Steam puts the sword before the second pause. The SFC version puts it after that pause. The trial follows Steam’s order. Variable 10 still selects item 34 hex and place 08 still selects Loanne. Five pixels separate the sword from “the” and Loanne from both adjacent words. The comma remains attached to the sword’s name. B61 retains the lower confession window. B60 closes that window before the reply. Both behaviors match the controls.

## Playthrough and branch coverage

The full Snes9x Khalid runs match on 24,851 field states, 6,684 recorded boss samples and 54 screenshots through the street. Khalid’s route does not reach B6B.

Three **assisted** comparisons reach B6B on B60, nested B60 and B61. They restore the common post-boss checkpoint and change the comparison flags for the branch decision. The original flags return on entry to the chosen event. The nested case also sets the outer return to FB:0E28, as in the earlier [farewell test](throne-farewell.md). These fixtures exercise both window layouts, live-name stack depths two and three, and the following speaker.

| Default name timing | B60, both depths | B61 |
|---|---:|---:|
| Enter B6B | 77,606 | 77,507 |
| First pause, original | 77,618 | 77,519 |
| First pause, English | 77,623 | 77,524 |
| First advance | 77,800 | 77,800 |
| Second pause, original | 77,824 | 77,824 |
| Second pause, English | 77,839 | 77,839 |
| Second advance | 78,000 | 78,000 |
| Third pause, original | 78,043 | 78,043 |
| Third pause, English | 78,032 | 78,032 |
| Third advance | 78,200 | 78,200 |
| Enter B67 | 78,212 | 78,214 |

The first two pauses become available five and fifteen frames later. The final pause begins eleven frames earlier. The recordings test the three listed taps. They do not test input edges during the changed drawing time. The verifier compares each foreground pixel and every live return, including the older text still visible as the window scrolls. Event, map, position, activity, party, RNG cursor and player name agree on all 6,598 samples in each pair. Full WRAM hashes can change within the translated scene. The next screen matches byte for byte. B67 is Monika’s objection, Steam 72831. It remains in Japanese here.

## Cartridge checks

The relocated event occupies 53:7680–77AE. The live reader begins at 53:7A00 and the ten name masks use 53:7C00–7E7F. The change at 53:600D redirects the failed event 851 check to the jump at 53:6074. The Caldawing success path is unchanged. The jump at 55:771B handles deeper callers after the bank 55 check misses. New markers occupy bits in 54:0ED0–0EF4. The directory and marker sweeps checked all 3,072 events and 229,379 cases. Bank 53 now has 1,722 active markers and bank 55 has 391.

Parent SHA-256 `492416d2b979ee737c5b8f0fe9a146be06d33d1f33af6270f48a50a235285d7b`. Trial SHA-256 `dd2ff2161bd2ceb07aed1326966c865234e3b857593a3ff580bc17afe0d1603a`.

```sh
python3 -B -m unittest discover -s tests -p 'test_throne*.py'
python3 -B - <<'PY'
from tools import throne_exile as x
base = x.SOURCE.read_bytes()
image = x.build(base)
print(x.verify(x.ROOT / "evidence", base, image)["routing"])
PY
```

Fresh evidence uses `x.record(root, base, image)` followed by `x.write(root, base, image)`. To compare an explicitly pinned combined candidate, supply `candidate=sha` to `record`, `verify_pair` and `verify_branches`. The routing verifier takes `verify_probes(root, base, image)`.
