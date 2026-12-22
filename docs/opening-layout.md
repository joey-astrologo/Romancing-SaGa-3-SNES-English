# English layout for Julian’s opening

The seven windows of [event 846](opening.md) can display the official English with the existing borders if we allow page breaks. Five windows fit in one page even with the longest tested name. The storm speech needs two pages. The sentence containing Sarah’s name fits in one page with the default name and needs two with the eight-byte example.

The [first English line](first-line.md), [Ellen’s two-page speech](storm.md), [Sarah and Thomas in the upper window](upper.md) and [Sarah’s live name](name-window.md) also run on temporary cartridges. This study uses isolated Mesen previews. The game still executes the Japanese commands and waits for seven confirmations. The previews test the layout and show proposed pages during those pauses. They do not implement English printing, scrolling, name substitution or extra input waits in the cartridge.

## Reproduce and review

Use the [regression setup](regression.md#run-locally) and run from the project root.

```sh
python3 -m tools.build
python3 -m tools.regression --layout --jobs 3
```

Pass the printed run folder to `python3 -m tools.gallery`. Open `work/screenshots.html` and choose any of the ten comparisons at the top. The original screenshot and the English preview are taken during the same speech pause in separate replays. The bars show horizontal use of the active window. On the custom name row the bar shows the game’s advance for all eight characters.

The first preview starts at frame 1302, after the normal Japanese capture on frame 1300. The English capture on frame 1308 gives Mesen six frames to refresh and precedes the blinking confirmation arrow around frame 1312. The other preview windows use five frames, except for the shorter custom-name pause, which allows three. A stale Japanese capture fails the ink check.

The private `opening_fit` section of `results.json` records the source lines, offsets, proposed pages, widths and byte estimates. It contains remaster text. Keep it and the gallery with the private test outputs.

## Seven windows

Every observed window has nine 16-pixel columns and three rows. This gives **144 × 48 pixels**. A line’s width includes its outline. The [layout code](../tools/opening_fit.py) breaks only at spaces, treats the name as one unit and minimizes the number of rows before balancing their lengths. The measured default comes from character 3 in the remaster character table. The Japanese script uses actor index 02.

| Window | Remaster line | Text origin in Mesen | Unwrapped pixels | Proposed row widths in pixels |
|---|---:|---|---:|---|
| Julian | 59172 | 96, 135 | 149 | 73, 73 |
| Ellen | 59200 | 16, 135 | 131 and 274 | 131 on page one, 97, 84, 87 on page two |
| Sarah | 59209 | 32, 31 | 256 | 135, 118 |
| Thomas | 59222 | 96, 31 | 290 | 90, 87, 107 |
| Ellen using Sarah’s default name | 59231 | 16, 135 | 341 | 101, 114, 120 |
| Laughter | 59246 | 64, 135 | 41 | Blank row, then 93 including 52 pixels of inset |
| Julian | 59256 | 64, 135 | 205 | 118, 84 |

Ellen’s storm speech has one SFC pause. The remaster inserts a pause and newline between its two sentences. Joining the sentences and wrapping at spaces still takes four rows. The preview keeps that extra pause as a proposed page boundary. When Sarah speaks, Ellen’s second page remains visible. Thomas’s window also stays visible during the next speech. The laughter retains the leading newline, with 13 four-pixel spaces placing the words near the middle of the window.

## Dynamic name

The English name command comes **inside** the sentence. Keep the two-byte `4A 02` substitution. Do not replace it permanently with the default spelling.

- Sarah advances 30 pixels. The proposed default layout places the name and the rest of the sentence on the third row. With these exact breaks, a name advancing up to 54 pixels fits.
- Rebalancing the whole sentence allows a name advancing up to 65 pixels. At 66 pixels the minimum becomes four rows. Eight capital Ws advance 72 pixels in this alphabet. This is a width stress test for a future Latin input screen.
- The [renamed Sarah replay](dialogue.md#a-name-that-depends-on-the-protagonist) actually enters eight Japanese characters. The stock font advances 112 pixels. The preview uses the glyphs from the supplied Japanese cartridge. It gives the name its own row followed by an 86-pixel row for the remaining words.

The gallery shows two alternatives. **Default name** uses the compact layout. **Long name** illustrates a shared two-page template that also fits the default name. Its first page is captured on Julian’s route and its second on renamed Sarah’s route. Using the shared template would avoid runtime reflow for this sentence. Keeping the compact alternative would require selecting a layout at runtime. Neither policy has been committed to the game.

## Storage estimate

The [room cartridge](english-cartridge.md) uses 23 glyphs. The [expanded study alphabet](../tools/latin.py) adds 13 more, including punctuation.

```text
! ' - H I L S T b g k l y
```

At the current 64 mask bytes and one advance byte per glyph, the additions cost 845 bytes. All 36 glyphs cost 2,340 bytes. These cover the two pilots, excluding any additional alphabet needed for arbitrary Latin player names.

| Component | Japanese bytes | One-byte Latin model | Room block model |
|---|---:|---:|---:|
| Julian | 17 | 31 | 49 |
| Ellen | 24 | 80 | 132 |
| Sarah | 25 | 50 | 82 |
| Thomas | 31 | 57 | 92 |
| Name substitution | 10 | 62 | 101 |
| Laughter | 11 | 22 | 33 |
| Rain | 20 | 43 | 69 |
| Other event instructions | 321 | 321 | 321 |
| **Event total** | **459** | **666** | **879** |

The two models budget the shared two-page name template and one delimiter per row, including the final pause on each page. The block model uses the [room encoder](../tools/cartridge.py) with as many 16-pixel blocks as each row needs. Letters crossing a block boundary appear in both blocks. The live name is always a separate two-byte command. The estimates omit any additional window clearing, page controls, pointer changes, timing compensation or new renderer code.

The run of FF bytes starting at file offset `3CE029` in bank FC measures 3,415 bytes. A block-format event plus a complete copy of the expanded alphabet would take 3,219 bytes and leave 196. The current room drawing routine alone takes 201 bytes. Reusing the existing 23 glyphs and adding only 13 here would cost 1,724 bytes including the event, but would require support for split tables. The [Japanese relocation trial](opening-relocation.md) checks the adjacent events, all four parties, name expansion and the handoff to `848` at this location. It covers the opening routes in Mesen. Other uses of the space still need investigation.

## Evidence

Two isolated sessions use the [Lua observer](../tests/mesen/opening_fit.lua). At `FF:1F7C` it records each Japanese glyph’s script cursor, code, active window, dimensions, row, column, tilemap address and horizontal phase. The model checks 106 draws on Julian’s route and 112 on renamed Sarah’s. The second window uses a work RAM offset of `40` hex. The test also checks the nested name stream and word wrapping in the original Japanese script.

For the preview only, the driver temporarily replaces the BG3 text map and 2bpp tiles during a Japanese pause, takes a screenshot and restores the original VRAM bytes. It can stage two complete panels at once. That takes up to 3,456 bytes of temporary pattern data. This test does not measure the cartridge’s available transfer time or prove that the ordinary allocator can reserve those tiles.

The checker compares each visible white ink pixel in all 14 panels against the composed lettering and the [reviewed masks](../tests/mesen/opening-fit.json). Each replay must also pass its Japanese screenshot checks and match the unmodified event sequence, arguments and handoff. The original pauses bound the previews. The first cartridge test preserves the Japanese pause. The storm build verifies the extra confirmation for Ellen. The [name cartridge](name-window.md) uses the shared layout with both sources of Sarah’s name. The [complete opening](finale.md) checks the final two panels and speech tails against these previews.
