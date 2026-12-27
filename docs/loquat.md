# Loquat trial and the remaining story branches

[18 comparisons](../work/loquat/index.html) · [Play both timings](../work/loquat/7d4b51e7/items/index.html) · [Checks](../work/loquat/verified.json) · [Pace through Damson](../work/cumin/progress.html#pace)

Damson remains the playable release. These sixteen distinct Steam entries across three original events are excluded from its totals. The combined trial rebuilds from Damson and passes a Japanese v1.1 IPS round trip in memory. Its eight new script spans in bank 46 appear only in this candidate.

## Two open decisions

* Muse’s dream, 572. The opening message clears after 1.1 seconds in A and 2.7 seconds in B. I recommend B for the 64 characters. One timer byte and the header checksums differ. Each speed passed eight assisted inventory cases over 21,844 paired ticks and 24 panels. Both accept the same final A press. The Silver Glove stays if present.
* Zweig, 5CC and 5D0. The same inputs give different opponents after registration. Each build also gives three different draws over three consecutive confirmation frames. All six brackets have twelve distinct teams. I recommend allowing the variation given the unchanged draw code and controls. The assisted hall comparison starts after registration with the same roster. The prize comparison gives the same medal, 10,000 aurums and three quest flag changes. Ten of eleven tournament records have direct screen evidence.

## What the inventory missed

[Branch checks](../tools/field_branches.py) compare the original callers and installed scripts on both images. They include the destinations of command 32. Six apparent omissions are handled inside their callers. Scripts 084 and 087 include the greetings from 085, 086 and 088. Boston’s 0BC includes 0BD. The seven butterfly scripts share 6AA’s ending. These ten installed callers match their compiled English data and marker positions. Castle Leonid’s 4DB uses 4DC’s companion test for both forms of the greeting. The 48F invitation lies past a return in 48E in both the original and translation.

The local branch checks cover 28 character paths through 469, 472, 490, 492, 553 and B33. They check the English markers, skipped native text and silent BE0 returns on the selected paths. The original Thomas gate skips 553. The English name initials and stock Monika avoid 4B1’s imported-name fallback. The aligned prices in 4F6 and punctuation in 852 remain intentional. Sixteen pub scripts use the existing speaker tests before B32. The 532 and 8F9 speaker redirects remain installed. The original call graph still lists 5CC’s helper. The trial uses a local skip and call at the text site.

These checks cover selected conditions, not every possible incoming state. Keep indirect calls, alternate entry points, ending triggers, the nine irregular triples and uncovered parts of credited events open. An English passage in a script cannot establish that every route through it is translated.

## Reproduce

Use `python3 -B -m tools.loquat_trial duke` for tournament recordings if missing, then `python3 -B -m tools.loquat_review` and `python3 -B -m unittest tests.test_loquat`. The review reuses available captures. Neither command exports a build.
