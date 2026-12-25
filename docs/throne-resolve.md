# How Katarina lost the Masquerade

[Dogwood gallery](../work/dogwood/joined/palace/index.html) · [Measurements](../work/dogwood/joined/palace/results.json) · [Standalone gallery](../work/throne-resolve/evidence/index.html) · [Previous exchange](throne-promise.md)

Mikhail tries to find out how Katarina lost her sword. Event B6C maps to Steam 72914. The Japanese SFC line names Katarina. The English Steam record leaves that name out and retains the live sword name.

> There is nary a soldier in the army who can match you for skill in combat.
>
> What foe managed to wrestle the Masquerade from you?

B65 uses 72805, 72807 and 72809. Steam 72807 is empty. Katarina’s first line remains on screen during both original delays. Seven skipped commands occupy the original seven draws.

> I...
>
> I'm afraid I cannot say...

B6D uses 72935. Steam again omits Katarina’s name.

> If you do not wish to confess, then I will not force you. Make haste!

The Japanese source check accounts for the remaster’s annotated extra pause, its two explicit breaks where the SFC wraps automatically and the SFC character code E5 for 一. The question still reads item 34 hex through variable 10. The surrounding word gaps measure five pixels. The new refusal and dismissal preserve the original windows, scrolling, pauses, movement and closing sequence.

## Controller route

Snes9x starts from blank SRAM. The player leaves the cell and reaches the three speeches through event 412. Both versions follow the [same earlier route](throne-promise.md). From B6C onward, these controller taps give the text time to finish.

| Pause | Original wait | English wait | A press |
|---|---:|---:|---:|
| Mikhail praises Katarina | 17,246 | 17,257 | 17,350 |
| He asks about the sword | 17,400 | 17,376 | 17,550 |
| Katarina refuses | 17,778 | 17,771 | 17,900 |
| Mikhail dismisses her | 17,936 | 17,935 | 18,100 |

The two timer cursors occupy frames 17,557–17,686 and 17,695–17,760 in both runs. At 18,109 the control cursor reaches FC:D79D. That is the exclusive end of B6D and also the start of B6E. The event ID remains B6D and the caller resumes on the next frame. Katarina never enters B6E on this route.

On the world map, A at 18,550 selects Loanne. Events 494 and 496 run at 18,611 and 18,778. A at 18,850 clears the Japanese warning and 43D begins at 18,869. All 18,940 event, map, party, activity, position, RNG, player name and input samples agree. The last unused text buffer differs after B6D because Steam no longer calls the character lookup there. The control retains Katarina’s name while the trial retains the Masquerade. The gate and map pictures agree byte for byte.

Three assisted replays start at the shared post-boss checkpoint. B60, nested B60 and B61 exercise both name depths. Two longer replays also check B70, B71, B6E and B72. Mikhail’s route reaches B6E at 80,655 and Monika’s at 80,656. The interview stays in Japanese in this trial. The original and translated inputs lead to identical interview pictures. Khalid takes his own farewell. All 24,851 field samples, 6,684 boss records and 54 captures agree there.

## Storage and verification

The expanded bytes from 53:6BA0 to 53:6FFF must match their mirror and the clean SFC data. The event scripts occupy 53:6BA0–6D1B. The six live masks use 53:6E00–6F7F. The reader at 53:6F80 runs only after the earlier event checks miss. The separate 54:0D74–0DA1 bitmap range contains 71 new markers. The selector and dispatch probes cover 3,072 slots and 229,379 samples.

| Build | SHA-256 |
|---|---|
| Restored Chestnut | `435fca6b531eb061feb479d579572d11a62b5f45798411222ae9b59897ed6d2a` |
| Standalone | `8eed6e650b35b5ecc7ee6e75594b805c9f72ae18d08bc21534602378000c4be8` |
| Guarded Chestnut | `dd163f14b39aa0ef7a5f94f5eafe887dac4467b85f3e55e501c60ce3e23f62c5` |
| Dogwood | `04c3d7f7f3393ab9dea7775ed283824f362c675ba1e8bf2251036ab941a6d557` |

The joined verifier compares both complete Katarina traces against the corresponding standalone runs and repeats the guarded campaign comparison.

```sh
python3 -B -m unittest discover -s tests -p 'test_throne_resolve.py'
python3 -B - <<'PY'
from tools import throne_resolve as q
print(q.verify_joined()["katarina"])
PY
```

To generate fresh evidence in new folders, use `q.record(root, base, q.build(base))` with the restored image and `q.record_joined(root)` for the combined image. Use `q.write(root, base, image)` or `q.write(root)` respectively.
