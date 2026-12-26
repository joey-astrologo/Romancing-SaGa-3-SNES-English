# Restoring battle timing after Bluebell

[Six paired views](../work/bluebell-battle/proof/index.html) · [Measurements](../work/bluebell-battle/proof/results.json) · [Original Yarmouth study](jonquil-battle.md)

The independent revision preserves the seven translated panels, their original placement, and all 200 changed pictures. It fixes two unrelated battles where the original expansion of the Yarmouth reader changed the timing of Japanese requests. The [old compiler](../tools/jonquil_battle.py) and its evidence remain available. This study writes no release files.

| Input | Revised output |
|---|---|
| Crocus `78d4b0f52185436f8640cd0834dd2a34740bd2a13fa721fbe501b3672f89ff9c` | `a958d147e04797b989590f40c44afbe7778c8cd4468cced67a4311ee8a224133` |
| Original Bluebell bedroom control `01cee5132371be15e54de474c7be519442789c5cc2f095b3b170b0fc01561150` | `caba7b9fc30bbff978a328a9dacee74b66d3b8e8a802639b22668cabd4826324` |

All standalone replays below use the Crocus input. The bedroom row records a rebuild only.

## Where the first version diverged

- Katarina's palace route and the same fight from the entry checkpoint both issue FD:2DA6 for actor 153D. Widening the previous cutoff through FD:2DC4 sent this unrelated address through the new party guards. The full work RAM digest changed for 226 samples, frames 27,211–27,436. The screen stream and gameplay columns remained identical. Khalid and the seven Jasmine and Narcissus recordings did not exhibit the problem.
- Sarah's FD:0F00 for actor 1597 at origin 120B fell through the extra Soilfish checks. On the original isolated battle overlay `9d7a5b0f`, the first changed bytes were stack locations 1F52–1F55 at 59,817. That picture was identical. The clock and party-block hash changed at 63,830, then the random cursor at 63,900. Restoring just the old lower branch reproduced all 6,000 samples from the checkpoint at 58,500. Disabling either upper change alone failed that check.

## Why the replacement is narrower

The party path changes the comparisons at FA:5E55 and FA:5E64. It enters the new code at 6E:36A0 only for FD:2D9C and FD:2DC4 candidates, then checks the bank, origin, actor, event, width and record length. It leaves the Sage fallback at 5E:EA09 unchanged. The low range uses ED:6090 and preserves the earlier Mirage Blade status save and mirrored validation. The bank already occupies the low accumulator from C2:CC72.

The enemy title fallback from 5E:A07D now enters ED:6168. It tests 32F6 and 3300 before any new draw. C2:CC76 stores X to direct-page AA before dispatch. On an unrelated miss, X still holds that word, so the code skips the redundant LDX at FE:AADA and resumes at FE:AADC. PHX and LDA AC follow, preserving the stack and replacing the temporary status flags. The prior Poison Fangs delay moves to 6D:A8B4.

The lower name reader branches from 5E:CB1D to 5E:CB80. Its ordinary fallback takes 132 master clocks and reaches 5E:B3C5. The old Warbat width check starts after 94 clocks. Only the Soilfish pointer and the Warbat alternate positions take the new branches.

The builder checks the earlier readers and the untouched mirror bytes in 5E:CB80–CBA0 and 6D:A8B4–A8FF. It verifies FF padding at ED:6090–61FF against the original cartridge and checks long references and the event index. ED:6070–608F remains untouched. The branch test executes 144,913 input and dispatcher combinations, counting nominal instruction clocks to shared code on every unaffected path. It excludes video stalls and interrupts. The recordings check actual execution.

## Evidence and limits

All ten earlier palace recordings now match Crocus, including the 30,977-frame cold Katarina route and its 9,187-frame checkpoint. Sarah's first 64,500 frame samples match Crocus. Her complete 214,724-frame walk also matches the archived sisters control `ef9e833c`, including memory, checkpoints and screenshots.

The ordinary 54,350-frame Yarmouth tape and five unchanged continuations match the control. On the two alternate controller routes, 68 and 132 frames respectively contain the translated titles. The older pixel, border, background and margin checks still pass. Seven of 78 CPU samples land within a graphics transfer. The subsequent phase, battle state, random cursor and outcomes match.

The 73 Mesen fixtures cover seven active draws, 31 prior or unrelated draws and 35 deliberately mismatched requests for the selected sources. All 31 prior or unrelated calls return at the original master clock. Active Tumble takes six additional clocks, Kick two and Soilfish sixteen. All seven finish on the original scanline. The deliberate mismatches keep the native buffers and return registers. Eighteen finish one scanline later within the same frame. The maximum measured delay is 784 clocks. Unrecorded encounters using those same six sources still warrant testing.

## Reproduce

Run `PYTHONPATH=. python3 -B -m unittest tests.test_bluebell_battle tests.test_jonquil_battle` to check both generations.

```python
from tools import bluebell_battle as b, crocus, crocus_sisters_run as sarah

base = crocus.read()
trial = b.apply(base)
# To record in fresh directories use these calls with new paths.
# b.record(root, base, trial)
# b.publish(root, base, trial)
# b.palace(previous / 'palace', trial)
# sarah.cold(previous, trial, True)
b.verify(b.FINAL, base, trial)
b.earlier(b.ROOT / 'v2', trial)
b.negative()
```
