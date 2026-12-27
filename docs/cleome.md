# Cleome · Army notices

[Comparison and all 87 lines](../work/cleome/index.html) · [Verification](../work/cleome/verified.json) · [Tests](../work/cleome/combined.log) · [Renderer](../tools/army_notices.py)

Cleome adds 62 of the 103 fixed army messages. Fifty use Steam English and twelve use [drafts for missing English](editorial.md). Repeated orders and remarks bring the count to 54 distinct texts. Together with the previous victory, formation prompt and matchup, 65 of 153 army messages with wording are complete. Attack award 43 remains partial.

The message directory, operands and cell counts in FD are unchanged. The two fallback paths of the matchup reader use a cursor lookup in bank 65 and Bold masks in bank 71. Single lines center within the window. Multiline pages keep a common left edge. A first trial treated a 40 wait operand as a window control, misplacing twelve lines. The parser now reads whole commands. For “1 hour passes...” choosing the nearest available tile reduced the difference between margins from twelve pixels to four.

The Snes9x fixture restores a pre-selection snapshot and supplies each message number in memory. The comparison checks the final white letters in every row against the Bold masks and checks for changes outside the text area. It compares the script cursor, row, width, random cursor, party and army state over 2,451 samples, plus a 15,168-sample survey of all 103 fixed entries. Only the planned horizontal offsets may change. Another 15,448 samples cover formation selection, awards, matchup, victory and the prompt. The matchup reader may use different temporary glyph bytes.

Run `python3 -B -m unittest tests.test_army_notices` to verify the retained evidence. Run `python3 -B -m tools.cleome` to rebuild and verify the pair. Complete campaigns, natural triggers and hardware checks remain for Phase 7.
