# Knee Split in Ellen’s opening

[Paired pictures](../work/fennel-mastery/knee/index.html) · [Isolated overlay](../tools/fennel_knee.py) · [Tests](../tests/test_fennel_knee.py)

This trial starts from fixed Fennel `e7474956`. It has its own cartridge digest `e348c66d3e9f0a11b163562b86d13f3f473a5402ecdbefe8f6032d0963e68a3a`. It leaves Fennel and its [three earlier notices](fennel-mastery.md) available separately.

Ellen earns skill 16 in the forest under both names. The local Steam entry maps なぎ払い at FD:2860 to “Knee Split”, and system line 342 supplies “You acquire {ACTION}!” The title uses the existing seven-cell panel and one clear pixel before the exclamation mark.

## Why the timing changed

Fennel’s mastery reader originally tested the three known skill IDs and then called the old Japanese renderer for skill 16. Those extra instructions changed the processor phase during the reward. The first recorded party differences came much later, at frame 29,323 for Luna and 29,684 for WWWWWWWW. Fennel preserved RNG and controller inputs.

The trial routes the final failed ID branch at 5E:EE39 through a check at 5E:EE6F. It accepts only skill 16 in a seven-cell window, after all original source and layout checks. The other paths return to 5E:EE67. The three already translated messages keep their earlier destinations and instruction counts. The new transfer uses spare bytes at 5E:F808 and 5E:F870. Its second line occupies 448 bytes at 60:D008–D1C7 in an unchanged expansion mirror. The first line is shared. A delay of 109,696 master clocks in the replacement drawing routine restores the observed CPU and sound phase. The study does not establish the timing of untested skill IDs.

## Cold replay proof

Each row uses three Snes9x recordings from power-on. The reference is Fennel without its mastery hook. Fixed Fennel supplies the Japanese picture and the earlier timing difference. The third recording runs the English trial. Both endings also match the older Dill recordings.

| Name | Picture | Party samples | Matching Dill files |
| --- | ---: | ---: | ---: |
| Luna | 25,965 | 35,510 | 47 |
| WWWWWWWW | 26,445 | 35,570 | 42 |

Both routes reach frame 37,000 using their usual inputs. All recorded party, wallet, RNG and input bytes match Dill. So do the route logs and the surrounding pictures. The verifier compares processor and sound state with the reference once before drawing and twice afterwards. Each later snapshot differs in 540 transferred video bytes, their matching work RAM buffers and six or eight stack bytes. It reconstructs both lines and checks the visible ink and outlines. Only the two sampled notification pictures are covered by the visual comparison.

Use `PYTHONPATH=. python3 -B -m unittest discover -s tests -p test_fennel_knee.py` to run the module checks. To repeat the recordings with local assets use an empty folder as `root` and call `k.replay(root, before, after)` before the following verification.

```python
from tools import fennel_knee as k
before = k.f.read()
after = k.apply(before)
root = k.ROOT
print(k.verify(root, before, after))
k.gallery(root)
```
