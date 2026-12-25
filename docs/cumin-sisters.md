# Sarah and Ellen at the Loanne pub

[Before and after](../work/cumin-sisters/paired/index.html) · [Cases](../work/cumin-sisters/paired/results.json) · [Thomas](cumin-thomas.md)

The private study builds on Thomas’s trial. Its SHA-256 is `f5ed098e4d275f14fede59930eb6ecdc3e8b30acc2559372b6e37d82ea293fe7`. It stays outside the playable build and the controller coverage totals.

## Script and names

| Event | Steam records | New address |
| --- | --- | --- |
| 48A | 50398, 50412 | 53:D890 |
| 48B | 50452 | 53:DAB1 |
| 48D | 50489, 50498, 50510 | 53:DC30 |
| 48E | 50528 | 53:DACE |

The source check matches all seven Japanese records with the cartridge, removing one extra line break in the remaster at 50412. It verifies Steam’s English including punctuation and pauses. Julian’s “I get it.” now has a manual pause. The two scheduled comparisons allow one extra press there and keep the final press at the same time. The 16 bytes at 53:DC20 remain untouched.

The original member and place calls still draw Sarah, Ellen and Sinon. The new reader checks the script limit, return address, length and raw name before substituting the Bold masks. Keyboard spellings and Sarah’s second mention use the existing name renderer. Each default and typed spelling has the same expected ink.

The 48E entry can reach either travel reply or the return at FB:32EE. No decoded event pointer enters the invitation that follows. The only decoded destination for 48F is in that tail at FB:3328. Keep the tail intact and leave 48F out of coverage. This analysis concerns the known event entries. It does not rule out an indirect engine entry.

## Evidence

The controller replay to Khalid’s table and the 16 Thomas visits agree byte for byte with their prior captures. The new tests supply temporary player IDs, names and speaker flags at that table. The two travel flags exercise shared Japanese replies 490 and 492. The recording uses Khalid’s original grammar flag, so it only verifies routing and unchanged rendering for those two replies. Check each role separately before translating them.

All 96 pairs match the party snapshots, random cursor, final picture and return frame. Sarah finishes at 80,591 or 81,116 and Ellen at 80,670 or 81,270. The comparisons cover 1,392 pictures, 672 English windows and 96 unchanged Japanese travel windows. Full visits from Sarah’s and Ellen’s openings remain open.

Only four of 3,072 selector rows and 169 of 229,379 marker results change. Mesen checks 6,195 earlier inputs. Thirteen synthetic 491 misses take the longer fallback and preserve their destination and registers. The other 6,182 match through the clock. Three new substitutions pass and 17 malformed inputs fall back.

Run `python3 -B -m tools.cumin_sisters_check` and `python3 -B -m unittest tests.test_cumin_sisters`. To regenerate in a fresh workspace with Thomas’s evidence, first run `python3 -B -c 'from tools.cumin_sisters_check import record; record()'`.
