# Myules · two controller routes

[Combined gallery](../work/myules/combined/index.html) · [Results](../work/myules/combined/results.json) · [Builder](../tools/myules.py) · [Tests](../tests/test_myules.py)

The town study combines the [pub](myules-pub.md), [Tatyana’s first contact](myules-chase.md) and [second contact](myules-second.md) on the same private 8 MiB image. Its SHA-256 is `05a57bac0c929e87a3b11ffe14efe46edac0daf4838f63ef5b99866792e34f1a`. It is based on Dogwood and contains only the three dialogue changes. The original 4 MiB preview is unchanged.

| Route | Steam records | SFC events | New Latin markers |
| --- | ---: | --- | ---: |
| Traveling Myules | 5 | 4CD and 4D1 | 69 |
| First exchange | 4 | 8BE and 8D3–8D5 | 22 |
| Second exchange | 7 | 8CE and 8D6–8DB | 100 |

The new slots formerly pointed to the original Japanese scripts. The pub’s 4CD menu table ends where 4D1 begins. Its final bytes are menu destinations. The last text in 4D1 needs a guard byte beyond the exclusive end. Both chase studies have separate guard bytes for each script. All three changes compose identically in either order.

## Replays

Three recordings start at power on with Katarina. The pub route follows all three choices. The first street recording isolates the opening reply. The second continues along the same route until the third exchange. The two street movies overlap. The 81,280 samples across the 57 recordings include those repeated frames, 37 single-button boundary checks, two additional pub branches and the assisted actor variants. The 123 captures include repeated poses.

Each game reaches 8CE on frame 19,814. At 20,135–20,137, the original caller 8BE runs again. During this return the combined study must follow the relocated first script even though the second script supplied the preceding dialogue. The check compares both the active instruction and the exclusive end. It independently compares the input, map, position, event, call depth, party, RNG, progress and the matching images. The pause arrow on the first recording is visible at 19,865 and hidden on the second at 19,882. The text pixels must agree and the earlier complete frame has its own check.

Katarina’s next exchange remains Japanese. The assisted speaker substitutions establish the replies and timings. They do not prove the other seven characters can arrive in the same party state. The story ledger assigns 298 records to 92 scripts including these three studies. Only the pub and longer chase controller recordings contribute new visits.

## Reproduction

Run `python3 -B -m unittest discover -s tests -p 'test_myules*.py'` with the local source database, Dogwood and the private recordings. Reproduce the two controller paths and assisted variants in a fresh folder with the following.

```python
from tools import myules as m
image = m.build(m.first.SOURCE.read_bytes())
folder = m.ROOT.parent / 'repeat'
m.record(folder, image)
print(m.write(folder))
```
