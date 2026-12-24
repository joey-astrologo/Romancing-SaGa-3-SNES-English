# Japanese event archive · reused menu selections

The [archive decoder](../tools/event_tail.py) checks five Japanese Rev 1 records, covering 319 instructions and 678 bytes. Two records previously lacked a complete selection context. Three already decoded from their local rows and now include optional rows from helper calls. The evidence concerns Japanese reassembly only. Gameplay decoding and English builds are unchanged.

## Two scripts reuse the chosen index

The interpreter keeps the selected row in `$D3BF` and the total in `$D3C1`. For `2F`, C0:2E73 substitutes the last index when the selection is FF and advances the script cursor by one plus twice the index. At C0:2E90 an event ID transfers control, while an inline command runs from the chosen position. For `30`, C0:2EA3 saves the original cursor and uses the same indexing rule to queue one word via C0:AF91. C0:2EDD then advances the saved cursor by one plus twice the **total row count**.

**4F6** confirms nine rows at FB:54A6. The first `2F` at FB:54A8 has seven `37 B0` positions, then `4E 02`, then `2E 2E`. The first eight positions converge at FB:54BB, skipping the final return. The script calls 51E, 51F and 8CD before reaching `30` at FB:54C8.

| Zero-based selection | Queued event or exit | Next observed cursor |
| --- | --- | --- |
| 0 through 7 | 4F8, 738, 4FA, 4FB, 4FC, 737, 73B, 4FF in order | FB:54DB for all eight |
| 8 | Return at the first table | FB:54B9 |

The ninth word at FB:54D9 is `2E 2E`. Its bytes count toward the resume address even though no tested selection queues it. The archive preserves it in the nine-word packet and marks index 8 unused. Interpreting those bytes as a separate return would put the next instruction two bytes early.

**684** confirms three rows at FB:D17F. The first `2F` at FB:D182 selects `4E 04`, `4E 02` or `2E 2E`. Indices 0 and 1 both reach FB:D189. Index 2 exits at FB:D187. On the continuing paths the second `2F` at FB:D1F9 sees the original index with `$D3C1` still equal to 3. Index 0 selects event 73C at FB:D1FA. Index 1 selects `36 AD 00` at FB:D1FC. The second instruction's archive count of **2** covers those two usable entry positions. A third position would be inside the operand at FB:D1FE.

## Optional rows

The [row analysis](event-rows.md) counts both outcomes of each gate, including early returns from helpers. For each candidate width it repeats the decode and requires identical instruction boundaries, arguments and call or transfer roles. The archive stores upper bounds in `row_limits`. Flags can correlate, so this does not establish which widths occur during ordinary progression.

| Event | Helper rows | Local rows | Widths tested | Selection |
| --- | --- | --- | --- | --- |
| 916 | 917 through 91B, each 0–1 | 2 | 2–7 | FC:5B3E |
| 93B | 93D, 0–5 | 1 | 1–6 | FC:6349 |
| 93C | 93D, 0–5 | 1 | 1–6 | FC:6383 |

## Unresolved loop limits

The earlier [openers](event-rows.md) A75 and A8D supply rows through loops A76 and A8E before the final row in A77 and A8F. Setting both flags C1 and C2 to 5 yielded a total of 6 at FC:9D47 and FC:A18B. Setting both to 6 yielded 7 in both cases. The fixtures stopped before any row selection. This rules out assuming an unconditional six-row limit from the interpreter alone. It leaves the legal range of these flags during normal play open. The archive records the two loops separately.

## Reproduce

Run `python3 -B -m unittest tests.test_event_tail` for the byte checks, action packet, delayed second selection, optional rows and invalid contexts. With Mesen installed, use a fresh output folder for the separate interpreter fixtures.

```sh
python3 -B - <<'PY'
from tools import event_tail, regression
root = regression.WORK / "event-tail-replay"
event_tail.capture(root)
print(event_tail.verify(root))
PY
```

[The checkpoint script](../tests/mesen/event_tail_checkpoint.lua) follows Katarina's opening through frame 7861 and saves the dispatcher just before event 406. [The fixture script](../tests/mesen/event_tail.lua) restores that state, substitutes the requested event at `$8D` and sets the following WRAM inputs.

* 4F6 clears flags CE, 97 and 42 and sets `$F31A` to 2000.
* 684 clears flag 80.
* A75 and A8D clear flags E4 through EE, set C1 and C2 to the chosen seed and set bytes F4CC and F4CD to FF.

D-pad and A inputs drive the twelve selection cases. Neither the row count nor cursor index is written by the fixture. These controlled interpreter tests do not establish that the seeded states can occur during ordinary play. Individual Mesen logs retain the emulator's WRAM warnings.

Each `tail.tsv` line records frame, marker, last event ID, script cursor, two script bytes, selection, total rows and bytes F4C2, F4CA and F4CB. A nested call can leave the last event ID changed, so verification uses the script cursor. The verifier checks all paths and then checks the combined SHA-256 of the 16 traces, including the frame numbers. The recorded digest is `556dfda87261bc2d8aa045de23a6ddac29e3049c14fd4483684d37e15540937c`.
