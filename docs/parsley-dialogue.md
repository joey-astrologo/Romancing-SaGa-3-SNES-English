# Decisions outside Loanne

[Compare the original and English gate branches](../work/parsley-dialogue/local/index.html). The ordinary Katarina and Thomas recordings visit these scripts without seeing the new lines. The dialogue pictures use assisted role and progress flags. Katarina’s sprite remains visible in Mikhail’s example.

## Matched text

| Event | SFC offset | Steam | Purpose |
| --- | --- | --- | --- |
| 494 | 3B340B | 50728 | Katarina explains why the party must leave her behind. |
| 494 | 3B342B | 50735 | Part ways with Katarina. |
| 494 | 3B3436 | 50737 | Do not enter Loanne. |
| 43D | 3B1C5B | 52210 | I cannot just abandon my charge in Loanne. |

The [builder](../tools/parsley_dialogue.py) checks the Japanese speech and two choices together against the continuous span in 494. It also checks the exact, unique 43D Japanese text. All four Steam entries use literal names. The [earlier menu study](loanne-party.md) established that the first row of each panel fills all nine cells. Repeating the line break there would insert a blank row. The speaker question and choice retain the original automatic wrapping and nine and two timing skips respectively. Mikhail’s reply uses two rows with one line break and six timing skips. The event-limit wait stays implicit.

## Why the speaker is the entry point

The first diagnostic changed both complete directory entries. With the same Katarina tape, Tatyana met her 24 frames early. Three downstream pictures changed. Each individual replacement alone missed the first contact at tick 19,651. Thomas’s player positions, event identifiers and party still matched throughout his route, but the last picture had changed. The rejected image `e21b057681ff87839088f47e6a4900b78a40eec047ea9455ea45dfa68c848770` remains reproducible via `parsley_dialogue.apply(base)`. Its recordings stay under `work/parsley-dialogue/paired`, `494` and `43d`.

The working version keeps both original event lookups. Only the native `4B 00` speaker instructions at FB:3407 and FB:1C57 change to `4F 5C`. The [speaker guard](../asm/parsley_dialogue.asm) runs from the former no-op fallback at 53:383B, after the existing checks for Sinon, Radom and victory. It checks bank FB, the address of the subcommand, event, original limit and depth. The companion choice is at depth two and the duty line at depth zero. On a match the original C0:2095 speaker handler runs in the same dispatch with its original operand. Other calls still go to C0:1C8C. The skipped paths never enter this code.

The two English tails occupy 53:6464–6547 and 53:6D20–6D7C with exclusive limits and a zero at each limit. The guard starts at 53:6D80 and ends before 53:6E00. Before writing, the builder checks the original mirrors, adjacent entries including 496, free marker bits, directory ownership, the 85B and 85C handlers, and common long-address instructions. It checks that the only native `4F 5C` calls are the four intended speakers. The long-address scan cannot rule out every indirect access. No new event entry or name handler is required.

## Evidence

The isolated parent is Parsley `01f462ea17fc84c39e3494b8e5686399b43e451b3b19bb8514ad42e02ae97d14`. The guarded image is `6b9f4364be87c5a7fe85e4754cfb9752a275320850550ec27f302d6b88019575`.

* The controller replays start from power-on. Thomas’s 137,415-frame journey and Katarina’s 34,700-frame journey produce identical traces and all 81 comparison pictures match. Both characters take the no-speech path through 43D. Katarina enters 494 at 18,611, sees the existing 496 refusal, and reaches 43D at 18,869. Thomas enters 43D at 114,863. The separate 18,940-frame comparison of Katarina’s refusal matches in every field and all 17 pictures.
* The [branch verifier](../tools/parsley_dialogue_check.py) checks 23 assisted pairs from tick 18,600. Temporarily setting character 07 to A or B shows the companion speech. The menu waits at 18,966–19,090. Both options, pressing Down and then Up, and all letter and highlight pixels match the expected behavior. The first choice enters 495 at 19,096, then B35 and B3A. The second reaches 43D at 19,113. The absent role bypasses the question. These flag checks do not prove recruitment or removal from an actual multi-character party.
* The other pairs check the branches for Monika, Julian and every value of F2 under the Mikhail flag. For F2 values 0–7 the reply reaches the original wait at 18,901, contains exactly 1,024 expected foreground pixels, and closes at 19,026. Values 8–F take the map branch. The skipped paths retain identical field logs, including the full WRAM hash. On speaking branches the cursor and WRAM hash differ. Inputs, events, positions, player name, RNG and party samples agree.
* The [Mesen fixture](../tests/mesen/parsley_dialogue.lua) tests 1,360 transfers through the actual selector, including every bank and 16 nearby misses per caller. This includes 85B, 85C and the disabled 85D. The independent routing probes retain all 3,072 directory results and change only the 48 expected bits in 229,379 dispatch samples.

Run `python3 -B -m unittest tests.test_parsley_dialogue`. To repeat into a fresh directory, run the following from the project root.

```python
from tools import parsley_dialogue as d, parsley_dialogue_check as c

base = d.parent.read()
trial = d.build(base)
folder = d.ROOT / "repeat"
c.record(folder, base, trial)
c.verify(folder, base, trial)
c.gallery(folder)
```
