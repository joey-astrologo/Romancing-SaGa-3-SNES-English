# Catmint · town choices and replies

[Comparison and searchable text](../work/catmint/index.html) · [Verification](../work/catmint/verified.json) · [Pace](../work/cumin/progress.html#pace)

The private build adds 145 Steam records across 73 scripts. Of these, 67 are selectable rows and 78 are other passages. The town menus include the Bloody Stake, Black Xuan, Magic Carpet, Snow Den and Mini Bar. Other examples include the mayor, Nina, Nefte, Buné, tower access and the two cargo offers. The court prompt in 41B is covered. The separate full-party reply in 41D still needs its live name.

The compiler compares the Japanese runs and fixed placeholders with the Steam source, checks fixed names against the database and preserves the surrounding commands. It accounts for one punctuation difference in Nina’s line 42497. The verifier reads back 170 pages and options, checks the encoded ink, positions, text order, control bytes, relative skips and block markers. The scripts use 11,062 bytes before alignment. Bank 73 has 12,144 bytes available.

The 22 paired Mesen samples trigger events on Julian’s opening map. They check script destinations, all 256 quest bytes before and after, and the selected index and row count on 13 menus. The 56 English captures check 66,416 foreground pixels for 57 records. Black Xuan’s three-choice route finishes four frames earlier. Two dark background pixels at (21,49) and (21,57) change shade. Its final frame matches the original two-choice route exactly. The tower and cargo samples cover selected answers only. Natural positioning, other party compositions and full routes remain for Phase 7.

Run `python3 -B -m unittest tests.test_town_choices tests.test_residents tests.test_batch tests.test_field_progress tests.test_checkpoint` with the stored paired captures. Run `python3 -B -m tools.catmint` to reproduce the build and gallery from Bellflower. The patch uses Japanese v1.1.
