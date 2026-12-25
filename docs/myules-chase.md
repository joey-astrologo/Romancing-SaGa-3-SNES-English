# Myules · Tatyana’s first encounter

[Before and after](../work/myules-chase/matched/index.html) · [Measurements](../work/myules-chase/matched/results.json) · [Builder and replay](../tools/myules_chase.py) · [Tests](../tests/test_myules_chase.py)

This isolated 8 MiB study starts with Dogwood and builds SHA-256 `655f543c798b9ae2eb9166e232ff9d2838a57c83b85e6593ce4543a5a02c6b71`. It changes four event overrides, their scripts and bitmap, and both checksum pairs. The Japanese events stay in place. Each replacement ends with a zero outside its dispatch range so the lettering reader cannot continue into another event.

| Event | Steam | Reply |
| --- | --- | --- |
| 8BE | 17355 | Got you! |
| 8D3 | 17995 | Eeep! |
| 8D4 | 18004 | Wait! What? |
| 8D5 | 18008 | Ellen says “What's with you, kid?” and Katarina says “Who is this child?” |

The two original 8D5 readings have the same Japanese. The English event uses the existing A9 actor flag to choose the Steam wording. It never writes that flag. The first trial returned one frame early on the seven assisted paths. Additional skips restored the original call depth at every sample, including the three different times when the game begins accepting input.

## Evidence and limits

Katarina’s recording runs from power on through 19,865 frames. It follows the exact Dogwood route through frame 18,940, selects Myules, takes the stairs and encounters the girl. At 19,640 both cartridges serialize identical states. They start 8BE at 19,651. The two speech bubbles wait from 19,682 to 19,780. The event ends at 19,790. The next interaction transfers to 8CE on 19,814. Its Japanese screen matches on the pair.

The seven 225-frame checks load each cartridge’s own checkpoint. Only the harness substitutes the low nibble at 7E:F4BE from 19,668 through 19,682. The character sprite stays Katarina. Every case verifies the message and reply pixel by pixel, current map, actor position, event, call depth, party, RNG, progression, input and return to 8CE. Code pointers, rendered text and the corresponding RAM differ. The recordings do not prove travel or recruitment with the other protagonists. Mesen checks all 3,072 selectors and 229,379 dispatch samples including 1,854 active bank 53 markers and 391 bank 55 markers.

Run `python3 -B -m unittest discover -s tests -p test_myules_chase.py` to verify. To repeat the captures in a fresh folder run the following from the project root.

```python
from tools import myules_chase as c
base = c.SOURCE.read_bytes()
folder = c.ROOT.parent / "repeat"
c.record(folder, base, c.build(base))
print(c.write(folder))
```
