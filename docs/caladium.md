# Caladium · Commander losses and surprise strategy

[Gallery](../work/caladium/index.html) · [Checks](../work/caladium/verified.json) · [Tests](../work/caladium/tests.log)

Messages 0, 1 and 22 use the Steam wording and the original sound cues. The script still chooses the commander or order, and the active side still determines the source. The first two reports allow the player, a different commander or the leaderless label. The unused order slots display Order 00 or Order 47, consistent with the earlier order reports.

The surprise strategy shares its six draws with the order in 192. The SFC inserts one blank before the order. The first transfer therefore uses the regular byte count. Caladium shares the letter images with 192, adjusts the prefix and moves the descriptors horizontally to center each order to the nearest tile. The fixture sets 7F:6CE1 on the selected side. The first test mistakenly set 6CE5, repeating the same order. The verifier now checks every source cursor in all 49 slots in addition to the rendered letters.

A trial routed the earlier matchup through an incomplete name table. Its negative controls caught changes to all 40 non-army slots. Caladium extends only the fallback after the existing matchup and castle checks. All 74 matchup comparisons agree, including the negative controls.

The assisted Snes9x checks compare 12,022 samples with Japanese v1.1 and inspect 115 images. Another 42,000 earlier samples and 737 pictures agree with Lobularia. These checks cover the text, timing, random cursor and recorded party and army state. Campaign triggers remain for Phase 7.

Run `python3 -B -m unittest tests.test_army_reports` for retained evidence and `python3 -B -m tools.caladium` to reproduce the private pair.
