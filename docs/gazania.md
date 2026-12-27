# Gazania · Army formations

[Gallery](../work/gazania/index.html) · [Image hashes](../work/gazania/verified.json) · [Renderer and fixtures](../tools/army_forms.py) · [Checks](../tests/test_army_forms.py)

The 32 SFC slots starting at FD:5740 match the Japanese Steam roster, with one shared stroke for 一. There are 22 different English names across 27 named slots. Slots 14 and 29–32 are test strings with no English entry. Column and Echo Ctr were previously translated. The original formation bytes stay intact.

The new lookup covers both source pages, with an empty guard page for FD56. The full award script still produces “Atk Wave is” and “Aero Wedge is” using the earlier graphics. The initial c85809dd timing trial changed the sampled clock at 7E:0361. Some rows on FD57 previously drew 52 master clocks faster per glyph. The final table places their masks in a separate range so the reader can reproduce both costs.

The Snes9x driver restores the second army encounter from Sorrel. For 14 pairs it supplies two row numbers, examines the ink and checks the rest of the screen. No forced enemy formations are played. A separate replay takes the original selection into the matchup. The 3,610 samples agree on the message cursor, selected command, clock and party page. The victory driver repeats 11 awards with four captain names. All 10,910 samples and 16 captures match Camellia.

The matchup still has untranslated names and soldier labels. Army messages remain open. The fixtures do not replace natural progression checks during Phase 7.
