# Direct event lookup in an expanded ROM

The [first expansion trial](event-bank.md) ran two translated events in bank 42. Its lookup still relied on a one-byte row index. This second trial replaces the lookup with one five-byte slot per SFC event number. It keeps the same verified 4 MiB Harbor reference and the same relocated events. The [Ridge preview](preview-ridge.md) still uses the original cartridge layout.

## Layout

Each slot at `41:0000 + 5 × event ID` holds the start offset, bank byte and exclusive end offset. The table ends at `41:3BFF`, below the bank 42 marker map at `41:4000`. A zero bank preserves the game's original lookup. The [reader](../asm/event_direct.asm) bounds the ID, reads the bank once and reads the other four bytes only when the slot is occupied. It leaves the original event number intact. The builder erases the old sparse records and index, moves both scripts and updates both checksums.

The table costs 15,360 bytes for all 3,072 IDs. This removes the one-byte index limit. It does not establish how many complete translated scripts will fit, or whether all other expanded regions are usable on hardware.

## Tests

[Captured results](../work/ridge2/expanded/results.json) include two distinct Mesen runs. The first resolves 52 relocated events and preserves 3,020 native destinations. The second fills all 3,072 slots with distinct synthetic destinations. The synthetic run stops at the lookup and never runs any invented event. The [probe](../tests/mesen/selector.lua) checks the exact address and read order, register state and returned bounds. Both runs made exactly one bank lookup per ID.

The trial with real events reproduces all 57 field, save and reload captures on three cores, along with the original SRAM. The assisted Sinon and nested return replays compare 80 dialogue tile buffers, 2,287 call records and 9,748 window records. All 144 relocated English markers were reached. The separate marker probe checks 73,730 cursor positions.

Use the [Ridge regression runner](regression.md#ridge-preview) to recreate these checks. The experiment uses only temporary cartridges. Verifying the rest of the added banks and physical hardware remains open.
