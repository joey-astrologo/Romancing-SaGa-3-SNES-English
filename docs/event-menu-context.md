# Menu context in the Japanese event archive

The baseline Japanese Rev 1 reader stops at **59 events** with “Option outside choice” or “Missing choice table.” The [archive helper](../tools/event_menu_context.py) recovers 52 of them and one supporting event, `882`. The 53 records contain 1,685 instructions and 3,728 bytes. Forty-one records have a fixed selection table, eleven supply rows to other scripts and one returns a confirmed selection. The [inventory](../work/event-menu-context/results.json) lists the individual sites and table entry addresses.

This study uses the original event pointers, event instructions and CPU dispatch routines. It changes no English text or playable image. No menu was exercised in an emulator for this study. The evidence establishes byte boundaries and local menu structure within the documented callers. Actual flag values, additional callers, visual layout and the safety of relocation remain separate questions.

## How a choice crosses an event boundary

The table at C0:3AD6 selects handlers for commands starting at `20`. Command `25` at C0:1F49 clears the choice state including row count D3C1. Each `26` at C0:1F55 registers another row and increments D3C1. Command `27` at C0:1F9E handles selection. Command `2F` at C0:2E73 reads the chosen index from D3BF. For FF, it uses the row count minus one. It advances by two bytes per index and checks whether the selected pair starts with a byte below `0C`. Such a pair is a big-endian event destination. Otherwise execution continues inline.

A table can therefore contain skips, two return bytes or an ordinary instruction at its last entry. The size cannot be recovered by counting consecutive event IDs. The helper checks the opener and the instructions that lead to a fragment, and carries the already drawn rows forward. A call that returns a confirmed selection supplies the count at the call site.

| Source and route | Fragments | Rows already present | Final table entries |
| --- | --- | ---: | ---: |
| `4C2` and the first menu of `684` call `4C4` after `25` | `4C5`, `4C6` | 0 | 2 |
| `5A7` | `5A8`, `5A9` | 0 | 2 |
| `5F5`, `5F6` | `5F8`, `5FA` | 1 | 3 |
| `67E`, `725`, `762` | `67C`, `728`, `763` | 1 | 2 |
| `937`, using the [two operands of 4F20](event-extended.md) | `939`, `93A` | 0 | 3 |
| `A04`, `A08` | `A05`, `A0C` | 1 | 2 |
| `AAC` transfers before the fragment calls `95F` | `AB1`, `AB4`, `AB9`, `ABC`, `ABE`, `AC1`, `AC3`, `AC5`, `AC8` | 0 | 4 |
| `AAC` transfers after `95F` returns | `85D` | 4 confirmed | 4 |
| Each caller invokes `882` immediately before `2F` | `863–86B`, `86D`, `873–87A` | 2 confirmed on return | 2 |

For instance, `5F5` opens at offset +24 and adds a row at +25. Its gate can transfer to `5F8`, which adds two rows. The three slots in `5F8` are `05 F9`, `4E 02` and `2E 2E`. Omitting the inherited row would miss the cancellation entry even though the bytes would still round-trip.

Event `882` contains `3D EF 00` at FC:4239. The [primary instruction widths](../tools/event_widths.py) identify this as a big-endian address for a byte substitution. The funds check at offset +34 either selects a skip to the opener at +39 or transfers to `884`. The menu path opens, registers two rows and ends with `27 2A 2A`. The helper verifies that each of the 18 caller tables follows the call with no other incoming edge.

## Calls, transfers and optional rows

The dispatch code at C0:2B6C and C0:2F5F examines either of two slots. Both can select a destination. The archive function `classify_gated(ops)` copies the operation dictionary and marks a low pair as a destination only when every incoming edge comes from a gate's second slot. Ordinary fallthrough or a skip reaching the pair preserves the call classification. The original bytes are identical for both encodings. Examples include the third path from `725` to `728` at +3B and the self-transfers in `A76` and `A8E`. All offsets in this document are hexadecimal.

Eleven row helpers can be recorded independently of the final choice count.

* `916` opens at +0E and calls `917–91B` in sequence. Each can return before registering its row.
* `93B` and `93C` each open at +04 and call `93D`. The helper can return early at several checks.
* `944–946` call `94F`, whose final instruction is `25`, followed by `947`, `949` or `94B`. The witness uses only the caller prefix through those calls.
* `A75` and `A8D` each end with a `3C 05 01 25` instruction, a separate `25` opener and a `32` jump to `A76` or `A8E`. A gate can repeat the row-producing script.

The helper declines seven records. `684` has a second `2F` without a verified fresh count. `944–946` contain optional rows and a second menu. `A77` and `A8F` use the preceding loops. `B2D` depends on the number of rows produced by `B2E`. A separate archive pass can review these independently. For `916`, `93B` and `93C`, the existing decoder counts only the rows physically in the caller. `CONTEXT_DEPENDENT` identifies these records so the archive can expose that limitation.

## Verification

Run `python3 -B -m tools.event_menu_context` for the static report and `python3 -B -m unittest tests.test_event_menu_context` for six focused tests. They check the complete original 59-event set, byte-identical reassembly, exact inherited counts, conditional helpers, gate-only and dual-purpose low pairs, and rejection of changed pointers, unsupported formats and a modified opener. The default window analyzer uses its existing decoding policy.
