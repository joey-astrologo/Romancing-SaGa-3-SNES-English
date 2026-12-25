# Pidona · one aurum short

[Before and after](../work/pidona-funds/boundary/index.html) · [Source](../tools/pidona_funds.py) · [Tests](../tests/test_pidona_funds.py) · [Inn follow-up](inn-dialogue.md)

The [port trial](pidona-port.md) reaches 51E, 51F and 520 on the way to the fare check. The game transfers to 884 when Katarina cannot pay. This second trial uses “I don't have that much.” from Steam 18441. The Japanese sentence is a byte match. The Steam label belongs to the circus, so the exact port source remains open for review. Steam 41080 uses the same Japanese sentence with a pause at the inn. The separate inn build keeps that reply inside 882.

The original event consists of eight characters and 43. The overlay uses eight Bold blocks and the same closing command. It occupies the last 40 bytes at 53:1FD8–1FFF, including the end sentinel. Its mask occupies 54:03FB–03FF. The parent digest, lower mirror, original 884 bytes, empty selector, empty mask and a scan for common long operands all have to match. Indirect consumers are still possible.

The trial SHA-256 is `65425a1d9c9c177e62b58a87dd6cd6e315063e0f628c66a29bb97862eeb8aa42`. It is separate from Redwood.

## Measurements

* The cold voyage starts from power on and reaches Ryblov. All 27,800 trace rows and all nine screenshots match the parent. The original game sends Souffle away and charges 100 of the starting 2,100 aurums.
* Each side resumes from its own frame 25,200 checkpoint. At 25,790 the test sets the balance to the price or one less. The game handles selection, payment, refusal and party changes. All eight exact fares reach the right destination with zero left. The seven destinations other than Ryblov keep Souffle.
* All eight short balances give the same English reply and return control at 25,965 with the original two members and balance. Every letter matches Bold at x64 and y143. The transfer, map, coordinates, activity, depth, random state, party data and button inputs match at each frame. The relocated cursor, script limit and rendering memory differ during the refusal.
* The 17 pairs provide 55,960 samples per image. Mesen checks 3,072 slots and 229,379 dispatch samples, including 2,496 active markers in bank 53 and 391 in bank 55.

Recheck with `python3 -B -m unittest discover -s tests -p 'test_pidona*.py'`. Recreate the gallery with `python3 -B -c 'from tools import pidona_funds as f; f.gallery()'`. Use a fresh path with `f.record(path)` for new captures.
