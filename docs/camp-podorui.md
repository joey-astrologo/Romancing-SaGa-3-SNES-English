# The Podorui exchange

[Compare the screenshots](../work/camp-podorui-review.html) · [Builder and verifier](../tools/camp_podorui.py) · [Place renderer](../asm/camp_podorui.asm) · [Tests](../tests/test_camp_podorui.py)

Steam lines 60958 and 60962 share a 144 × 48 window in event 852. The first line appears by itself during a timed wait. The two rows below follow automatically. The previous Japanese request stays in the large window at the top of the field.

| Line | Row as drawn | Width |
| --- | --- | ---: |
| 60958 | Podorui? | 47 px |
| 60962 | Great. First goblins, | 107 px |
| | now vampires. | 74 px |

## Live location and timing

The game still looks up place 11 with `3B 0B`. The new renderer checks the script bank, event, limit, return address, five bytes of spelling and current character position. Three blocks hold the question. Two empty blocks complete the five native draws. Two non-drawing commands replace the ellipsis. The Japanese timed wait `2B 10` and the newline both remain.

The Japanese reply uses `4A FE` for the noble title. The Steam line omits that title. The English reply uses the three frames formerly spent processing the title in work RAM to draw three blocks of text. The verifier checks the change separately at each of the three frames. Two newlines, twelve draws and six non-drawing commands occupy the same 20 frames as the Japanese response. The script cursor at the final input pause is still `ED:669D`.

## Controller routes

Four Snes9x pairs start from power-on with blank FF saves. Julian’s second schedule changes a later input. Both images reach each of these checkpoints at the listed frames.

| Hero | Timed wait | Reply starts | Input wait | Advance |
| --- | ---: | ---: | ---: | ---: |
| Mikhail | 6,674 | 6,709 | 6,729 | 6,751 |
| Julian, both schedules | 25,994 | 26,029 | 26,049 | 26,071 |
| Khalid | 23,744 | 23,779 | 23,799 | 23,821 |

The verifier compares 71,020 pairs of samples, accounting for the moved script and three title frames. All 67 previous screenshot pairs match byte for byte. In the eight new pairs only the lower-right window changes. Its white pixels match the expected Bold masks during the timed stop and again during the input wait.

## Assisted checks

The [Mesen fixture](../tests/mesen/camp_continued.lua) redirects a room interaction to event 852. It also tests the [earlier greeting](camp-advance.md) after moving the start of that event. The default case uses the normal spelling. Two assisted cases substitute a three-byte and an eight-byte name during the lookup. These cases test the default-name guard separately from character creation.

The place expands at frame 10,428 and returns at 10,434. Both images enter the timed wait at 10,436, begin the reply at 10,471 and pause on 10,491. The tile capture at 10,503 checks all three rows, including the empty blocks and two earlier slots already used by the game. Both images advance at 10,602. Subsequent checks include the Loanne address, inventory grants and later name expansion.

## Storage

Event 852 now starts at `ED:64A0`, 61 bytes earlier. The greeting’s saved return moves to `ED:64A5`. Its existing renderer is reassembled with that address. The new place instruction starts at `ED:6647`, returning to `ED:6649`. The renderer starts at `ED:C3C0` and the five masks occupy `ED:C440–C57F`. The builder verifies the original location record, English source, script bytes, placement, marker table and IPS round trip.

A [read and execution watch](../tests/mesen/camp_podorui_space.lua) on Relay observed zero accesses to the new script prefix, renderer, masks and their HiROM mirrors over 16,500 frames of the assisted route. This is evidence for that route only.

The trial has 107 translated passages across 52 scripts. Its 1,276 markers include 435 in ED. The seven remaining script intervals contain 4,104 FF bytes. CPU probes cover all 3,072 directory entries, 24,576 primary positions and 4,096 additional positions. A disposable test image also exercises 1,784 patterned positions.

## Reproduction

```sh
python3 -m unittest tests.test_camp_podorui
python3 -m tools.camp_podorui
python3 -m tools.camp_podorui --recheck work/camp-podorui
```

A fresh replay prints its directory. Use that directory with `--recheck` to revalidate the files and regenerate the gallery. The [standalone report](../work/camp-podorui/podorui.json) compares Relay `9db767a3` to `b389b4c5`. Integration uses `camp_podorui.build(parent)`, `cursor_map(trial)`, `run_variant(root, parent, trial)` and `verify(root, parent, trial)`. The optional `controls` directory lets the combined replay reuse existing Relay captures after checking image hashes.

The [combined Harbor report](../work/harbor3/camp/podorui.json) for `3790d338` passed all four controller pairs, the 3,097 interpreter records across the three assisted comparisons, and every selector and marker probe. The controller traces and 75 screenshots also match the standalone trial byte for byte.
