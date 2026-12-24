# Japanese event archive · optional menu rows

The [row decoder](../tools/event_rows.py) recovers ten records from the Japanese Rev 1 event banks. Their **635 instructions occupy 1,509 bytes** and reassemble exactly. The [earlier menu pass](event-menu-context.md) established the related row helpers. This pass checks the scripts that open those menus or act on the selection. It uses the original ROM and pointer boundaries. There are no English edits or claims about which options a player will see.

## Why several widths can share one encoding

Command `25` resets the menu, `26` adds a row and `27` or `31` ends row collection. The branch at C0:1F97 lets `31` enter the same selection logic as `27`. At C0:2E73, `2F` uses the chosen index to select a starting position in steps of two bytes. Each position may hold an event ID or the start of an inline instruction. A final position can begin an instruction longer than two bytes.

The row counter follows both outcomes of each gate, including paths that return to the caller before drawing another row. It stops at confirmation or return. This is a conservative set of paths. Correlated flags may remove some of those paths in play.

For every resulting width, the decoder re-reads the complete region containing the selection and checks every target. All variants must give the same instruction starts, arguments, calls and transfers. The only allowed difference is the count attached to `2F`. The archive records the **upper bound** in that field and flags these events in `VARIABLE_ROWS`. Treating that number as a fixed visible count would overstate the evidence.

| Event | Selection addresses | Row counts checked | Largest table entry |
| --- | --- | --- | --- |
| `565` | FB:7DA3 | 1–6 | `33 B0 00` |
| `B2D` | FC:C607 | 2–6 | `4F 2B B0 00` |
| `944` | FC:659B and FC:65C5 | 1–4 for each | `4F 2B B0 30` then `37 B1` |
| `945` | FC:667C and FC:66A6 | 1–4 for each | `4F 2B B0 30` then `37 B1` |
| `946` | FC:675F and FC:6789 | 1–4 for each | `4F 2B B0 30` then `37 B1` |

## Evidence from the caller and helper scripts

**Party members.** At FB:7D9B in `565`, the last byte of `3C 00 02 25` is a window operand. The following call to `566` reaches `33 B1 00 0B 2F 0B 2E`. Both low pairs are gate destinations. They select either `B2F` or `B2E`, which open at FC:C66D and FC:C63D respectively. The member tests use `45` at C0:2F22, choosing an early return or another row. `B2F` contributes one through six rows and `B2E` one through five. `565` confirms with `31`. In the other caller, `B2D` calls `B2E` directly, adds a final row and confirms with `27`.

**Two menus in succession.** Each of `944`, `945` and `946` has three conditional rows and one unconditional row. Each later calls `94F`, whose final byte at FC:6A2C opens the next menu. The next call goes to `947`, `949` or `94B` respectively. Those helpers can return after zero through three rows. The caller adds a final row before its second confirmation. The two tables are proved independently.

**Openers followed by a jump.** The end of `A75` has `3C 05 01 25`, a separate `25` at FC:9D16 and `32 0A 76`. The end of `A8D` repeats that structure with the opener at FC:A15A and `32 0A 8E`. The reader checks those destinations and the corresponding repeat paths in `A76` and `A8E`. These two opener records contain no table count.

## Limits

* The downstream selection scripts `A77` and `A8F` have five `37 B1` operations followed by a gate. That layout suggests a six-position table. The preceding loops depend on values supplied through flags C1 and C2, and this analysis establishes no five-row cap.
* The second `2F` in `684` lacks a locally confirmed count. Reusing the first count of three would place the third target inside the `36 AD 00` instruction. The first menu's third path appears to return early. Proving the retained selection across intervening work requires separate evidence.
* In `4F6`, a later `30` follows several calls and a nine-row menu. Eight event IDs and `2E 2E` follow the queue command. Unlike `2F`, the command at C0:2EA3 resumes past the entire table, so different counts alter the physical instruction boundaries. This decoder leaves that case open.

## Recheck

Run `python3 -B -m unittest tests.test_event_rows`. The six tests exercise the ten exact encodings, conditional counts, selection entry points, opener operands and wrong pointer contexts. Negative cases deliberately change a call to a transfer or combine adjacent return bytes when another table entry is added. Both still have identical raw bytes and must fail the layout check.
