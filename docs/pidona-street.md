# The Pidona palace district

[Paired screenshots](../work/pidona-street/paired/index.html) · [Frame counts and checks](../work/pidona-street/paired/results.json)

Katarina and Souffle leave [the docks](pidona-port.md), go north and talk to the man at the top of the street. He explains who owned the mansion. The party then heads west and up the palace steps to talk to both guards. The guards share one script.

| Event | Japanese script | Steam line | English |
| --- | --- | --- | --- |
| 538 | FB:69AA | 65747 · pimest3 | The mansion to the right of the Royal Palace once belonged to House Claudius. |
| 534 | FB:6947 | 65715 · piguard | This is the Royal Palace. |

The source check reconstructs both Japanese scripts from the local database and compares the resulting bytes with the original event ranges. For 右 it selects the original encoding 23 79. Both English sentences retain the Steam words and punctuation. The four lines for the mansion measure 131, 105, 74 and 99 pixels in Bold. The Steam pause after “belonged” and subsequent line break scroll the text one row to show “to House Claudius.” Each guard’s 133-pixel answer fits one line.

## Replay evidence

The Snes9x pair starts from power-on with controller inputs only. Each run lasts 27,240 frames, including the 25,200-frame journey to Pidona. Both reach map 001 at frame 25,741. The activity, event, map, position, call depth, place buffer, RNG, player name and party/flag digest match on every sample. The full memory digest and script cursor are compared through frame 26,030. After that, the comparison checks each new script entry, limit, text block and wait separately. The four translated screens match all expected Bold pixels. The nine other captures match their controls byte for byte.

| Speaker | Interaction begins | Japanese final wait | English final wait | Control returns in both runs |
| --- | ---: | ---: | ---: | ---: |
| Man on street | 26,031 | 26,060 | 26,125 | 26,215 |
| Right guard | 26,776 | 26,785 | 26,787 | 26,965 |
| Left guard | 27,017 | 27,026 | 27,028 | 27,175 |

**One additional press** advances the Steam pause in 538. The English script waits at 26,055 and gets A at 26,114 for three frames. The next press at 26,210 closes both versions. The guards require the same number of presses in both versions.

The guard’s English line becomes responsive **two frames later**. Four extra pairs start from a saved dock checkpoint and repeat the controller route up to a single A pulse at the right guard. Neither version takes the pulse at 26,787. Only Japanese accepts it at 26,788 or 26,789. Both accept it at 26,790. Each accepted press exits five frames later. An earlier tap leaves the answer on screen. These checks cover the two guards on this visit with Katarina. Other characters, later quest states and the Maximus diversion remain untested here.

## Private overlay

The [port trial](pidona-port.md) parent is `1f120addc2d8dfc09d53209421d2baf44e1f3b870d33f6957e599762f5dee21f`. The standalone result is `db9740a0fb7e925a2c76fa5dfb919cf00aabb1ed2305b03be758a274a8607969`.

The two directory entries point at 53:2500 and 53:252C. The scripts and terminators occupy 175 bytes through 53:25AE. The 37 new block markers occupy bits in 54:04A0–04B5. No new reader code is needed. The guards check the preceding 95F boundary, the original scripts, both empty directory entries, the 13:2500–27FF mirror and the unused marker region. A scan rejects common long operands referring to the proposed script range. It cannot exclude indirect accesses on other routes. Mesen checks 3,072 event selectors and 229,379 dispatch samples, including 2,525 active markers in bank 53 and 391 in bank 55.

To reproduce, use the existing port trial and its recorded dock checkpoint. Choose a fresh output directory for each replay.

```sh
python3 -B - <<'PY'
from tools import pidona_street as street
base = street.SOURCE.read_bytes()
root = street.ROOT / "repeat"
street.record(root, base, street.build(base))
print(street.write(root))
PY
python3 -B -m unittest discover -s tests -p test_pidona_street.py
```
