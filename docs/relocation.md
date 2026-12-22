# Moving Katarina’s choice across banks

Event `401` can run from another ROM bank with the same event number, choices and continuations. The trial moves its 70 Japanese bytes from `FB:08B4` to `FA:5840` in a temporary Mesen cartridge. The [room reconstruction](dialogue.md#the-choice-in-monikas-room) supplies the program. The original ROM and private Japanese database keep their original layout.

## Why leave the pointer table alone?

The game stores consecutive ends. In bank FB the first two little-endian words are `00B4` and `00FA`, relative to `0800`. Changing the start of `401` also changes the end of `400`. Changing its end changes the start of `402`. The event number itself determines the bank. A different word alone cannot place the program in FA.

| Event | Original CPU range, end excluded | Check |
|---|---|---|
| `400` | `FB:0800–08B4` | Ordinary return route through the chancellor. Compare all 126 dispatches including the temporary name bytes. |
| `401` | `FB:08B4–08FA` | Original and moved versions run the same first visit, both choices and two isolated early returns. |
| `402` | `FB:08FA–090A` | Isolated locked-door message. Compare the 15 dispatches and a full screenshot. |

## How much space is visible?

The builder records `event_banks` in `work/report.json`. Each table has 1,024 slots in 2,048 bytes. The measurement counts consecutive `FF` bytes from the last event end until a different byte or the end of the bank. Other data follows the runs in FA and FC. Empty event slots share boundaries and contribute no storage.

| File bank | CPU bank | Empty slots | Script bytes | First byte after scripts | Consecutive FF bytes |
|---|---|---:|---:|---|---:|
| 3A | FA | 50 | 20,439 | `3A57D7` | 2,089 |
| 3B | FB | 159 | 63,481 | `3BFFF9` | 7 |
| 3C | FC | 138 | 55,337 | `3CE029` | 3,415 |

The three runs total 5,511 candidate bytes. Even if all were usable, the [modeled sample](feasibility.md) grows by 29,001 bytes before font and layout costs. These runs alone cannot accommodate that growth. Other scenes or subsystems may still use the candidate space. This experiment reserves only the two measured subranges below for its duration.

## Exact changes

The [trial builder](../tools/relocation.py) requires the verified 4 MiB Japanese Rev 1 image after both decoded events have been reassembled. File offsets below are hexadecimal.

| Offset | Bytes changed | Purpose |
|---|---:|---|
| `001B86` | 4 | Replace `STA $7B` and `SEP #$20` with a long call to `FA:5800`. |
| `00FFDC` | 4 | Update checksum complement and checksum. The trial checksum is `41F0`. |
| `3A5800` | 34 | Run the original store and check the requested event ID. Override the script location for `401` only. |
| `3A5840` | 70 | Store the reconstructed Japanese script, ending just before `3A5886`. |

The original selector has already computed its start and end at the call site. The routine saves the flags and accumulator, compares the 16-bit event number at `$8D` and, for `401`, writes `5840` to `$78`, `FA` to `$7A` and `5886` to `$7B`. It restores the accumulator and flags, executes the displaced width change and returns to `C0:1B8A`. The local skips and the two big-endian event targets remain valid at the new address.

The audit checks each span, the checksum and complement, the image length and every intervening byte. It compares all 3,072 stock event boundaries and payloads. The unit suite also restores the four original spans and requires equality with the source.

## Replay the experiment

```sh
python3 -m tools.build
python3 -m tools.regression --relocation --jobs 3
```

The [full regression command](regression.md#run-locally) adds combat, business and libretro checks. Only the five `mesen-moved-*` sessions receive the temporary trial image. No ROM is exported. The `relocation` entry in `results.json` gives the trial hash, measured ranges, changed bytes and paired cases. Keep these artifacts local.

The [Mesen driver](../tests/mesen/opening.lua) watches the original location for stale reads during relocated runs. It watches the candidate range for reads on the corresponding original routes. The script never writes the new address into emulator RAM. The cartridge performs the redirection. For each event the driver records the selector call and the actual bank and bounds at its return.

The checker rejects reads outside the new room range, then subtracts the displacement from room addresses for comparison. It checks every recorded frame, script read, state and destination against the corresponding original run. The options comparison allows the red pulse to vary in intensity. The [existing visual expectations](../tests/mesen/dialogue.json) apply to both images.

| Case | Expected observation |
|---|---|
| All room entries on the first visit | Transfer to `842` from `FA:5845` |
| Wait | Select `40D` from `FA:5882` and advance the story flag to 3 |
| Prepare | Return at `FA:5884` and leave the flag at 2 |
| Blocked actor | Change one flag on re-entry and return at `FA:584C` |
| Blocked story | Change a different flag on re-entry and return at `FA:5853` |
| Door | Replace the request for `406` with `402` in both runs and read `FB:08FA` through `FB:0909` |

The door case tests the interpreter in isolation. It does not demonstrate travel to the actual door. The experiment keeps the same length, Japanese font and timing. Longer text, absolute addresses inside other scripts, unrelated uses of the candidate area, full-game compatibility and physical hardware remain open.
