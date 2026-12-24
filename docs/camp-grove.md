# Mikhail thanks Monika

[Compare the windows](../work/camp-grove-review.html) · [Builder and verifier](../tools/camp_grove.py) · [Name guard](../asm/camp_grove.asm) · [Tests](../tests/test_camp_grove.py)

Grove finishes line 60876. The SFC window has four rows and three input stops. The first two rows scroll away at the final stop, leaving Mikhail’s thanks and his [question about the escort](camp-brook.md) on screen during [Monika’s reply](camp-vale.md).

| Input stop | New rows |
| --- | --- |
| First | So the brute has finally given in<br>to his lust for power. |
| Second | Monika, you risked<br>your life to warn me of his plot. |
| Third | I should scold you, but... thank you.<br>And these people are...? |

The wording is a concise adaptation of the Steam dialogue. The full English text would take too long to draw before the last recorded button press. “You risked your life” conveys the danger of Monika’s trip. “I should scold you” shortens Mikhail’s rebuke so it fits in one row above his original English question. The builder verifies the Steam source and the Japanese script bytes before applying these editorial changes.

## Timing on the original map

The Snes9x tests replay four pairs of controller schedules from power-on with blank FF save data. One Julian schedule delays a later button press. Each pair reaches the same three advances and the same destination. The verifier checks 71,020 frame samples, models the different instructions within the speech and accounts for the earlier script prefix moving by 201 bytes.

| Hero | Brook waits | Grove waits | Advances on both |
| --- | --- | --- | --- |
| Mikhail | 6,192 / 6,235 / 6,250 | 6,206 / 6,234 / 6,267 | 6,211 / 6,241 / 6,271 |
| Julian, both schedules | 25,512 / 25,555 / 25,570 | 25,526 / 25,554 / 25,587 | 25,531 / 25,561 / 25,591 |
| Khalid | 23,262 / 23,305 / 23,320 | 23,276 / 23,304 / 23,337 | 23,281 / 23,311 / 23,341 |

With the default name, the first pause starts 14 frames later, the second starts one frame earlier and the third starts 17 frames later. A brief tap during those intervals could behave differently. The tested schedules spend five, seven and four frames respectively at the completed pauses. The final 26 frames of drawing include two scrolls, each taking three frames.

Of 115 screenshot pairs, 99 match byte for byte. The other 16 checks compare the foreground pixels against the Bold font and require identical pixels outside the changed rows. The question and the reply from Sinon remain unchanged after the scroll.

## Live names and assisted checks

The Steam address to Monika uses slot 6. The [guard](../asm/camp_grove.asm) checks the bank, event, event end and return address before passing the name to the [greeting renderer](camp-advance.md). That renderer checks length, spelling and glyph position. A changed name uses the stock lettering and comma. The English continuation starts on the next block boundary, leaving a small gap after the default name.

The [Mesen fixture](../tests/mesen/camp_grove.lua) redirects an interaction in Katarina’s room into event 852. Two cases temporarily replace Monika’s name during lookup, changing a single glyph or using an eight-byte name. These use scripted Japanese names and bypass the name-entry screen. The verifier checks the name buffer, drawing routine, return address and the exact visible letters and tiles on pages 3–5, including the scrolled name. The other 32 page snapshots and the guard snapshot match across each pair.

| Name | Waits | Advances |
| --- | --- | --- |
| Default or changed glyph | 8,288 / 8,465 / 8,648 | 8,442 / 8,622 / 8,802 |
| Eight bytes | 8,288 / 8,470 / 8,648 | 8,442 / 8,622 / 8,802 |

The eight-byte name adds five drawing frames at the second pause. That case uses an assisted replay. The controller schedules use the default name.

## Storage and reproduction

Event 852 starts at ED:619D and still ends at ED:6A92. The builder adjusts the earlier greeting and three name guards from Brook. It keeps the question and subsequent instructions at their previous addresses. The [storage watch](../tests/mesen/camp_grove_space.lua) recorded no reads or execution of ED:9B40–9B7F, the new script extension or their HiROM mirrors on the default Brook replay. That check covers only this route.

The 52 scripts contain 112 complete passages and 1,469 markers. The selector and marker probes cover 3,072 lookups and every marker. The seven tracked gaps total 3,333 bytes, including 413 directly before event 852.

Use the local project inputs, assembler and emulators from the project root.

```sh
python3 -B -m unittest discover -s tests -p test_camp_grove.py
python3 -B -m tools.camp_grove
```

To verify the saved standalone captures, run `python3 -B -m tools.camp_grove --recheck work/camp-grove`. The dialogue-only trial SHA-256 is `3a3d88b7b9fb93c06d04f7305fd86cb6dbfbcb823e8d52c8bad98fed82eb0b95`. The combined trial uses the same verifier with Brook as its parent.
