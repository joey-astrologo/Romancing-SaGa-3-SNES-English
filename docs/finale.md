# Julian’s opening in English

The [opening cartridge](../tools/finale.py) now draws all seven speeches of [event 846](opening.md) in English. The group laughs and Julian suggests going inside before the rain. The scene uses nine pages because Ellen’s storm speech and the sentence with Sarah’s name each use two. The game still looks up the name from the character table or the player’s entry.

This is a private test of one event on Japanese Rev 1. Event `848` and the later tavern conversation retain their original Japanese text. The name screen still uses the Japanese keyboard. The [combined cartridge](combined.md) includes both this scene and Katarina’s English [room choice](english-cartridge.md). The [four-emulator tests](opening-cores.md) replay both name paths through the clouds in event `848`.

## Read the scene

```sh
python3 -m tools.build
python3 -m tools.regression --finale --jobs 6
```

Pass the printed directory to `python3 -m tools.gallery` and open `work/screenshots.html`. With `--finale` alone the first comparison shows the two new pages together. Choose **1 · Julian** and continue through **9 · Rain** to see the Japanese original next to each English page. Each two-page speech shares a single Japanese reference. Add `--cores` for two four-emulator comparisons at the top of the gallery. The [full regression command](regression.md#run-locally) adds combat, business, the separate room cartridge and save tests.

## Where to look in the replay

Each Mesen session starts from power-on. The regular Julian run records the following pauses and enters event `848` at frame 1942. The frames reflect the test controller schedule. The player chooses when to advance.

| Page | Speaker or action | Pause frame | Screenshot under `mesen-finale-julian/first/` |
|---:|---|---:|---|
| 1 | [Julian](first-line.md) | 1288 | `page.png` |
| 2 | [Ellen starts her reply](storm.md) | 1455 | `storm.png` |
| 3 | Ellen finishes her reply | 1530 | `ellen.png` |
| 4 | [Sarah above Ellen](upper.md) | 1589 | `together.png` |
| 5 | Thomas | 1662 | `thomas.png` |
| 6 | [Ellen, before the name](name-window.md) | 1704 | `lead.png` |
| 7 | Ellen, after the name lookup | 1760 | `name.png` |
| 8 | Group laughter | 1826 | `laughter.png` |
| 9 | Julian and the rain | 1887 | `rain.png` |

The [layout study](opening-layout.md) provided the line breaks and independent visual references. The cartridge uses the original game’s window, pause and transfer commands. The [Lua observer](../tests/mesen/first_line.lua) records the renderer’s bus reads, screenshots, and BG3 tile maps and patterns. It never injects English text or tiles into the running scene.

## The last two speeches

| Speech | Remaster line | Japanese file offset | English CPU range | Bytes before and after |
|---|---:|---|---|---|
| Laughter | 59246 | `3C152D` | `FC:E36F–E392` | 11 → 36 |
| Rain | 59256 | `3C154A` | `FC:E3A5–E3EA` | 20 → 70 |

Laughter keeps the original position command and all three speech tails. The leading newline reserves the first tile slot and leaves the first row blank. Thirteen spaces indent the lettering by 52 pixels. The six blocks of lettering and three trailing blank draws occupy the middle row. The pause remains the eleventh dispatch. The last row stays blank.

The rain window opens with the original player-window command. The English rows occupy 118 and 84 pixels of the available 144. Eight blocks, a newline, six blocks and one trailing blank draw precede the pause. All 17 dispatches retain their earlier frame slots. The game closes the window, fades out and transfers to `848` at `FC:E3EE`.

Shorter input schedules leave just six frames between the laughter pause and the close command, and five for rain. Both captures occur four frames after the pause. The checker compares the full 144 × 48 text area and the 168 × 16 strip containing the speech tails with the layout previews. It checks the lettering against the [existing preview masks](../tests/mesen/opening-fit.json) and verifies the usual Julian captures against the [new window references](../tests/mesen/finale.json).

## Timing and branch checks

| Replay | Laughter pause | Rain pause | Event 848 |
|---|---:|---:|---:|
| Julian | 1826 | 1887 | 1942 |
| Julian, extra reading time | 1886 | 1947 | 2002 |
| Fixed name, Julian and Sarah tavern routes | 1736 | 1767 | 1792 |
| Renamed Sarah, Thomas and Ellen tavern routes | 2096 | 2127 | 2152 |

All ten replays are paired with the [five-window cartridge](upper.md). Eight enter the opening and check the nine pauses, 131 Latin block draws, both name sources and the transfer to the next scene. The paired traces retain every frame, including the original branch decisions in the four tavern replays. Mikhail and Khalid exercise the neighboring events without invoking the new renderer.

The new code changes neither the name command at `FC:E336` nor the return address `FC:E338`. It changes the script end on the saved stack entry to `E3F1`. The [unit tests](../tests/test_finale.py) reject the old end, changed speech tails, a missing dispatch, an incorrect line layout and overlapping storage. A separate fault test cleared one foreground bit of the capital H at file offset `3CEBCB`. The emulator checker rejected row 1, tile 6, using zero-based indices.

## Cartridge audit

The two speeches add 75 bytes. The script occupies 913 bytes from `FC:E060` through `FC:E3F0`, leaving 15 bytes before the font data. The renderer grew by 20 bytes to check both new speech ranges. The original 32-byte width area could not hold 33 characters. The new table follows the two default-name masks. The final word read uses one extra byte beyond the last width.

| File offset | Bytes | Contents |
|---|---:|---|
| `001B86` | 4 | Event selector call |
| `00FFDC` | 4 | Complement and checksum `E3DD` |
| `3A5880` | 369 | Drawing routine |
| `3A5A00` | 128 | Sarah’s default name |
| `3A5A80` | 33 | Letter widths |
| `3CE030` | 34 | Event selector |
| `3CE060` | 913 | Expanded opening script |
| `3CE400` | 2,112 | Foreground and outline masks |
| `3F1FF7` | 5 | Font hook |

Exactly 3,569 bytes differ from the verified source. All 3,072 original event ranges and their contents are intact. Earlier test builds keep their original hashes. The runner removes temporary ROMs after use. Keep the local captures and gallery private.
