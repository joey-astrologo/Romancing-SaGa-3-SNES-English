# Amaryllis · Rendezvous, forest and diversion

[Gallery](../work/amaryllis/index.html) · [Verification](../work/amaryllis/verified.json) · [Tests](../work/amaryllis/tests.log)

Entries 15, 52, 53 and 114 retain the Steam wording. The default name and suffix share a strip. Edited names use the pen position after the last letter to align the apostrophe on the same grid. The remaining movement report uses the original text draws, including the short transfers that move as the length of the name changes.

We tested all eight defaults and seven edited names in Snes9x. Each of 5,025 samples matched Japanese v1.1. All 60 captures matched the intended pixels, including punctuation and the unchanged area outside the text. The 493 earlier pictures matched Lantana. Of 30,905 earlier samples, 28 reflected a change to the source bank at 0409 from 66 to 54 during the default names. Every other recorded field matched, including the random cursor and party and army state. These checks use assisted scenes. Campaign triggers and final wording remain for Phase 7.

Run `python3 -B -m unittest tests.test_army_unit` to check the retained evidence or `python3 -B -m tools.amaryllis` to reproduce the private pair.
