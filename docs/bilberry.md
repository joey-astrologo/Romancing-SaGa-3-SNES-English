# Bilberry · Shared choices and the diagnostic menu

[Six screenshot pairs](../work/bilberry/index.html) · [All 802 match locations](../work/bilberry/verified.json) · [12 tests](../work/bilberry/tests.log)

This is a private trial on Damson. The Japanese v1.1 IPS round trip passed in memory. Leave the playable release at Damson until the next combined checkpoint. The eight label placements use original SFC text and leave the Steam count unchanged.

## Choice sites

The [scanner](../tools/field_matches.py) counts the original 556 occurrences of field command 26. A count includes shared script rows and unused branches. It cannot tell us how many choices a player sees.

| Handling in Bilberry | Sites |
| --- | ---: |
| Bold text immediately follows the marker | 510 |
| Dynamic place labels | 10 |
| Padded text or a role switch | 7 |
| Past the 48E return | 2 |
| Shared party name rows, including the five in A1A delegated to B2E | 16 |
| Forge labels, equipment and skip choices | 4 |
| Redirected 494 and 8F9 choices | 4 |
| Pending Zweig choices | 3 |

The 529 selected sites include the two past the return. The remaining 27 are reconciled against the original call sites. The [Loquat tests](loquat.md) cover the dormant invitation. The [Bramble fixtures](bramble.md) exercise the five party choices.

## Steam matches

The private [baseline](../work/bilberry/damson.json) preserves the Damson count before any new release. The 568 uncredited Steam records with exact Japanese byte matches produce 802 locations. Of these, 480 match the numbered strings. The six Steam labels mesa69, mesa6a, mes70c, mes70d, mesa77 and mes8cb confirm six irregular hexadecimal patterns. The other three are 0BF (9A8, an empty English record in Steam), 4F5 (924) and 803 (803). The last two contain only Arabic digits. All nine lack direct calls in the original script and actor checks. Keep an eye out for computed references in final testing.

The remaining 322 locations include 106 where the wording occurs in the installed scene, 91 with overlapping Steam wording, 60 matches to 15 port exits, 36 fragments, ten pieces of dialogue matching unrelated choices, six helper matches, five in the dormant invitation and eight in the two pending trials. The scanner reads fixed Bold glyphs at verified marker addresses and skips repeated glyphs crossing a tile boundary. It compares case and whitespace insensitively. Finding words within a script alone cannot establish speaker, route or timing. The fragment count includes empty translation fields attached to longer lines. Steam messages without exact Japanese byte matches are outside this comparison.

Recruitment uses “Add to party.” in 23 scripts and “Recruit.” in four. Anna’s short and long menu entries follow different source records. Buné uses “Talk it out.” and both Robin farewells read “Robin out!” in the installed scripts. The [editing log](editorial.md) records the spelling variants.

## Diagnostic command

BFB is a developer diagnostic menu. A CPU caller at C0:B83A loads the event number through command 1711. The menu includes two toggles, the map and tile numbers and four binary attribute rows. No ordinary player route has been established. The trial changes only the BFB selector, text and marker data, and checksums. It preserves the access path, BFC–BFF operations, live value reads and all digit prefixes. The event uses 48:DE28–DEC4 including its terminator. The Loquat trial writes separate bytes.

The [Mesen fixture](../tests/mesen/diagnostic_menu.lua) supplies Sinon and an in-memory command after releasing the opening. The original game sets up its own pointers and executes both selections. An earlier trial scrolled the title off the top. Shorter padding fixed it. The next trial read the first tile attribute seven frames early. Seven one-tick skips restore the original reads. All four settings pairs now return their original bytes at frame 1733. The checks compare 4,368 English foreground pixels, selection colors, map and tile numbers and the full four-row binary region. The developer screen uses no changes to normal inputs or the save format.

Run `python3 -B -m tools.bilberry` for missing captures, `python3 -B -m tools.bilberry_check` for the gallery and `python3 -B -m unittest tests.test_bilberry tests.test_loquat tests.test_sloe` for regression checks.
