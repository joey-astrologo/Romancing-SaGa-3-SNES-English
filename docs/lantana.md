# Lantana · Siege and diversion reports

[Comparison](../work/lantana/index.html) · [Verification](../work/lantana/verified.json) · [Tests](../work/lantana/tests.log)

The castle gate message in 51 and the 5, 10 and 20 hour reports in 115, 116 and 122 use the full Steam wording. In 79 and 188, the archer and trebuchet reports use the SFC drafts from the directory. The original sounds still pace the heading and the longer report.

The commander table now compares a complete saved script address at twice its low byte. This keeps nearby addresses distinct. The original renderer controls the live name, with the Myrtle scratch repair intact. The earlier menu timing and byte counts are preserved. A trial missed the ten-hour name because it used the call address in place of the saved script address. The final test requires the letters to match for every name length.

The nine steps after the commander in 51 can each fall on a short DMA depending on the length of the name. A table uses the current letter count modulo eight to choose among layouts. This fits the entire sentence across 25 tiles and leaves the engine's text cursor unchanged. The first word in 115 uses the same method. New artwork and descriptors use reviewed gaps in banks 54 and 58. Odd descriptor addresses identify the new queue. The transfer marker remains distinct from the cleared name scratch.

All 12,685 new Snes9x samples agree with Japanese v1.1, including party, troops, random cursor and text position. Earlier name, award, wide, fixed and timed message checks total 21,025 samples and 445 pictures. These are assisted captures. Campaign triggers and proofreading remain for the final phase.

Run `python3 -B -m unittest tests.test_army_banner` to verify the retained captures and `python3 -B -m tools.lantana` for the private pair.
