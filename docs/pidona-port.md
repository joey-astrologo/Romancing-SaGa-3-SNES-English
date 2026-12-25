# The Pidona ferryman

[Eight voyages](../work/pidona-port/paired/index.html) · [Fare spacing](../work/pidona-port/spacing.html) · [Timing, balances and map IDs](../work/pidona-port/paired/results.json)

This study continues [the voyage from Myules](myules-ferry.md) on Redwood. Katarina arrives in Pidona with Souffle and 2,100 aurums. Walking south and talking to the ferryman brings up the nine-choice ticket list in event 4F6.

## Source and visual review

Steam 63594 gives “Here's a list of possible destinations and their accompanying fares.” The nine choices span 63605–63644. The Steam rows split the place names, prices and trailing Leave option at different points from the Japanese rows. The source check rejoins each language before comparison. Steam spells out Ryblov in the first choice. The SFC keeps its live slot 03 command because the translated place table gives the same spelling. All eight original 3B references remain active.

The town reader checks the event, parent address, limit and Japanese place bytes. Names use Bold at the native **14-pixel** character interval of this particular ticket list. The first scratch version used the standard 16-pixel dialogue path, causing prices to drift into the following rows. Splitting each mask at 14 pixels and returning to FF:2066 lets the game put each block in its original column. No price, separator or alignment commands changed. The tests reconstruct all eight names from the masks and compare the resulting pixels with Bold.

The first colon pixel remains at x = 145. All 1,116 price and colon pixels, including selection colors, match the native list on each tested choice. The narrower English lettering leaves more space before the prices. The comparison counts empty columns between the final letter and the colon at native resolution.

| Destination | Gap in Japanese | Gap in English | Fare | Final balance | Arrival map | Control returns |
| --- | ---: | ---: | ---: | ---: | --- | ---: |
| Ryblov | 51 | 70 | 100 | 2,000 | 0DC | 27,646 |
| Myules | 50 | 69 | 200 | 1,900 | 061 | 27,466 |
| Wilmington | 8 | 50 | 200 | 1,900 | 216 | 27,473 |
| Yarmouth | 50 | 55 | 300 | 1,800 | 0E4 | 27,472 |
| Faros | 50 | 75 | 300 | 1,800 | 219 | 27,457 |
| Zweig | 37 | 74 | 500 | 1,600 | 0C3 | 27,455 |
| Vanguard | 35 | 56 | 500 | 1,600 | 319 | 27,369 |
| Great Arch | 8 | 46 | 1,000 | 1,100 | 28A | 27,441 |

**Spelling exception for review.** Steam 64869 says “Ship to Vangaurd? 'Fraid you just missed it.” The independent trial corrects only “Vangaurd” to “Vanguard”, matching Steam’s place table and live ticket name. A test pins both spellings so a change in the source cannot pass unnoticed.

## Gameplay checks

* The paired Snes9x power-on runs reproduce the 25,200-frame Redwood trip through the Myules ferry. The first changed trace row is 25,276 when the ferryman begins talking. The Japanese greeting waits at 25,295 and English at 25,304. A single A press first works at 25,298 and 25,307 respectively. The four paired one-frame probes cover each boundary and its preceding frame. The normal press at 25,460 works in both versions. The fare list is ready at the same time, 25,594.
* Ryblov is the only selection that makes Tatyana leave on this route. The original 51F and 520 handlers charge 100 aurums. Event 8CD shows Steam 17815, “But I don't wanna go!” Both versions reach that wait at 25,880. The party still has two members and 2,000 aurums during the objection. B36 and B3A execute at 25,991 and 25,994. The final party has one member. The other seven trips retain Souffle and deduct their listed fares.
* Each other destination, Leave and B cancellation run from an identical checkpoint made at the dock. Leave and B both finish at 25,806, with two members and unchanged funds. All twelve standard pairs together cover 49,680 frames per side. They compare buttons, map and position, activity, event number, call depth, live place buffer, RNG, party and flag digests on each frame. The screenshots outside the changed text match exactly.
* Two of those twelve pairs use assisted states. For the missing ship, the test sets the low nibble of 7E:F4B5 to A at 25,809 and restores it one tick later. The native 51E check redirects the Vanguard ticket to the missed-ship response. The reply waits at 25,831 and returns at 25,965 without charging a fare. For insufficient funds, a test sets 7E:F31A to 99 at 25,790 and selects Vanguard. The original shared refusal 884 runs at 25,816. The final balance stays 99. **The 884 text remains Japanese in this image** pending the shared-message pass. The Maximus diversion to event 500 is also untouched and was not reached.

## Cartridge checks

The private trial SHA-256 is `1f120addc2d8dfc09d53209421d2baf44e1f3b870d33f6957e599762f5dee21f` on Redwood `dfb1523e37c92166b6f4c46e321e0d446baa5103a188fdaf30129ef04454e1e6`. Events 4F6 and 8CD occupy 53:1E28–1FD4. Event 51E uses 53:2178–21D2, leaving the byte at the earlier AAC script limit 53:2170 unchanged. The marker ranges are 54:03C5–03FA and 54:042F–043A. One fallback jump at 5D:C042 continues to the new reader at 5D:D000. A miss continues to 54:212A. The reader, place descriptors and 2,560 mask bytes fit through 5D:DBFF.

The guards check the earlier ferry and AAC boundaries, both expanded and original mirror bytes, the native column return, and six pre-existing long-operand patterns and their mirrors. A static scan cannot rule out indirect reads on other routes. The recordings reach all 50 new markers. Mesen checks all 3,072 selectors and 229,379 dispatch samples with 2,488 active markers in bank 53 and 391 in bank 55.

```sh
python3 -B - <<'PY'
from tools import pidona_port as port
base = port.SOURCE.read_bytes()
root = port.ROOT / "repeat"
port.record(root, base, port.build(base))
print(port.write(root)["routing"])
PY
python3 -B -m unittest discover -s tests -p test_pidona_port.py
```
