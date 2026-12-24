# Event lookup and expanded font storage on one cartridge

The integrated trial uses the [event table](selector.md) and the [relocated font](storage.md) together. It runs the same two English scenes as the [playable pilot](playtest.md). The reference measurements below use the original combined lettering from before the Bold update. The trial runs in temporary ROM copies and leaves `build/latest-build/` alone.

## Reproduce the tests

Follow the [regression setup](regression.md#run-locally). Use these commands for the integrated trial and the original combined reference.

```sh
python3 -m tools.build
python3 -m tools.regression --integrated --saves --jobs 8
```

The first line of the regression output gives a private run directory. After the run passes, use that path for the separate font capacity test.

```sh
python3 -m tools.font_slots "<run directory>"
```

Adding `--storage --directory` to the regression command also runs the two earlier experiments separately. The [runner](../tools/regression.py) then requires the integrated cartridge and the table-only cartridge to give byte-identical CPU lookup logs, including the number of comparisons for each ID.

## Layout

CPU addresses are hexadecimal. Ends are exclusive.

| Contents | Start | End | Bytes |
|---|---|---|---:|
| Room script | `FA:5840` | `FA:58D7` | 151 |
| Event selector | `FA:58E0` | `FA:5934` | 84 |
| Default name | `FA:5A00` | `FA:5A80` | 128 |
| Reserved widths and final read | `FA:5A80` | `FA:5B01` | 129 |
| Drawing routine | `FA:5C80` | `FA:5E01` | 385 |
| Two table entries | `FA:5E20` | `FA:5E2E` | 14 |
| Opening script | `FC:E060` | `FC:E3F1` | 913 |
| Reserved glyph masks | `ED:D000` | `ED:F000` | 8,192 |

The renderer ends 31 bytes before the event table. The current table location can fit 68 entries. Moving the masks leaves 2,447 consecutive bytes after the opening script. The 4 MiB trial changes 3,990 bytes from Japanese Rev 1, with checksum `CC61` and SHA-256 `d02bb190b9e4ac54cf5ee6cdd59432a3bc9cfb39aa7b05e43ca3a148270c6aa7`.

The [unit tests](../tests/test_integrated.py) independently merge the changes from both earlier experiments and compare every byte outside the checksum. They reject an overlap of even one byte with the drawing routine, an entry inside future width storage and a stress table that would consume unused glyph slots.

## Event lookup and gameplay

The two real table entries redirect only `401` and `846`. Mesen checks each of the 3,072 event numbers on that image and again with 593 dummy entries. The old synthetic table at `ED:C400` would overlap 1,079 bytes of the new font. It now resides at `ED:6000` for both stress tests. This placement applies only to a disposable lookup test. The dummy destinations are never executed.

The report stores the two CPU sweeps in `integrated.sweeps` and the raw logs under `integrated/selector-pilot/` and `integrated/selector-stress/`. The ordinary replays in `integrated.pairs` compare against the original combined build. With all three cores enabled, they cover 15 Mesen cases and 24 libretro cases. The Mesen observer verifies the new selector entry as well as each sequential 64-byte mask read, including the order of the letters.

The integrated trial matched 39 paired replays, including 91 event selections and 3,546 mask reads in Mesen. Of 268 visual checks, 266 matched the original combined build exactly. The locked door and the outcome after Wait each matched a different animation phase already approved in the [Japanese references](../tests/mesen/dialogue.json). Differences were confined to areas of 6×7 and 5×7 pixels respectively.

The additional `saves.integrated` cases cover three writers and 27 restarts after Katarina chooses Continue preparations. Each core exchanges saves with the Japanese game across all core pairs and with the original combined pilot on the same core. Each core also reloads its own integrated save. This covers slot one at a single point in the story.

## Testing all 128 slots

The ordinary build contains 36 distinct characters. The [capacity test](../tools/font_slots.py) copies 92 repeated letters and their widths into the unused slots in a temporary image. It changes only the corresponding letter indices in Julian’s script and refreshes the checksum. Each new slot must produce exactly the same ink as its source. No new letter designs are approved by this test.

Julian’s opening uses 125 distinct slots in this copy. Katarina’s choice uses the remaining three for C, N and W. Mesen checks all 507 glyph reads across the two scenes, including the last mask at `ED:EFC0` and the width read spanning `FA:5AFF–5B00`. All 30 screen comparisons and both event traces matched the original combined pilot. Clearing one ink pixel in the final slot in a separate negative test caused the opening tile check to fail at row 2, column 10.

The larger font still needs design and visual review. Additional events may use other parts of the ROM, and hardware compatibility remains unverified.
