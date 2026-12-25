# Marjoram · Ellen’s Knee Split

[Joined comparison](../work/marjoram-knee/joined/index.html) · [Joined results](../work/marjoram-knee/joined/results.json) · [Isolated comparison](../work/marjoram-knee/isolated/index.html) · [Tests](../tests/test_marjoram_knee.py)

The [Knee Split overlay](fennel-knee.md) translates skill 16 in the existing victory window. The English title uses Steam’s “You acquire {ACTION}!” and preserves the one-pixel gap before the reward exclamation mark. Two natural Ellen replays now check the entire animation and the later departure from camp, along with the original [three notices](fennel-mastery.md) on Thomas’s and Khalid’s routes.

| Cartridge | Without Knee Split | With Knee Split |
| --- | --- | --- |
| Fennel | `e7474956` | `e348c66d` |
| Marjoram, with the chancellor scene | `b46bbefb` | `9d2c6468` |

The comparison also uses `c6d7e876`, the Fennel control made before adding the mastery reader, to establish the previous execution timing. The joined controller runs agree with the corresponding standalone controls.

## Ellen’s two openings

Snes9x starts from power-on and plays each route to frame 37,000. The comparison checks a digest of every frame from 25,000 onward and captures 120 raw frames around the reward for each name. A separate player-state recording covers party, inventory, money, flags, RNG and input.

| Name | English title visible | Sampled party records | Earlier difference in party data |
| --- | --- | ---: | ---: |
| Luna | 25,940–25,983 | 35,510 | 29,323 |
| WWWWWWWW | 26,420–26,463 | 35,570 | 29,684 |

All 71,080 state records and the corresponding traces match Dill. Of 24,002 video samples, only the two 44-frame notices differ from the pre-mastery control. The verifier checks every changed frame against the Bold ink and outline masks, including the closing fade. It uses the original Japanese color on each frame and checks that the last eight vertical pixels arrive on the second frame. Six full snapshots confirm processor and audio timing before and after the draws. The only expected differences after drawing are the graphic buffers and a few stack bytes.

On Luna’s route, the previous mastery fallback shifted 452 video frames starting at 29,444. All 452 now match the earlier timing. The WWWWWWWW route’s one-frame party difference had no visible effect at the exit.

## Existing rewards

Thomas’s 100 recorded files and Khalid’s 72 recorded files match their earlier Fennel replays byte for byte. These include 162,266 field records, 197,897 combat samples, full processor snapshots and 748 reward frames. The gallery extracts Shadow Weave, Lightspeed and Blunt Strike from each trial’s own recordings. The check covers these four notices and these controller routes. Additional skills and other emulators still need separate testing.

## Local verification

Use `PYTHONPATH=. python3 -B -m unittest discover -s tests -p test_marjoram_knee.py`. Full verification requires the private recordings and cartridge inputs. Run the following to check both galleries and their evidence.

```python
from tools import marjoram_knee as j

j.standalone()
j.joined()
```

To make fresh recordings, use `j.replay(root, control, trial)` with an empty folder, followed by `j.verify(root, control, trial, write=True)`. The joined check uses the independently recorded timing control under `j.ISOLATED`. Keep the earlier Fennel evidence available.
