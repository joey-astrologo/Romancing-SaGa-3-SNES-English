# Anise verification

[Paired review](../work/anise/field/index.html) · [Story tracker](../work/story-map/anise/index.html) · [Results](../work/anise/field/results.json) · [Console checks](hardware-anise.md)

The private 8 MiB trial has SHA-256 `490cefeebbb75d6a1d31bb6379014919e1edf7d1455dcc08c21c198eae4066f2`. The [builder](../tools/anise.py) reproduces this image from Clove with the changes applied in either order. Three controls omit the dialogue, battle labels or menu names individually. Juniper Events remains the standard 4 MiB build.

## Two stops on Thomas’s route

[Leonid’s cave hint and the family reunion](../work/anise/field/route/index.html) use Steam 46082 and 58223. The [compiler](../tools/anise_road.py) checks the Japanese source bytes, preserves the native event transitions and wraps the English between the original waits. A five-frame hold before the cave flag restores its original timing. Steam ends 46082 with a pause. The SFC controls the end of the speech itself, so the event keeps its original two explicit waits. Both scenes preserve the full Steam wording. The snapshots check every pixel of the lettering on five settled pages.

Clove and Anise each start from power-on with the same revised Thomas input recording. The old stress recording pressed A before the longer second page in Pidona finished. The revised recording lets both versions finish before the press 30 frames later. It also waits for a pedestrian at the inn entrance and gives the party time to reach the counter. The comparison checks every input, party state, player coordinate, story event, random state, clock and balance across 137,415 frames. It checks 24 full memory snapshots per side. Thirteen battles end on the same frames. Both versions reach the street with one jewel and 2,620 aurums. Three pedestrian regions in the final street picture differ by 803 pixels. No player or background change occurs elsewhere in that picture.

The later victory report in 4E2 remains an experiment. Its two waits match the reference but Thomas’s path through Myules diverges at frame 115,609. Keep it separate until the later route passes. The [castle entrance and audience](snow-leonid.md) and [solo inn grammar](snow-inn.md) are also separate studies.

## Menus and battle

See [companion names](anise-menu.md), [battle recordings](anise-combat.md) and [Peck and Lobo](anise-peck.md). The 25 companion records include two Robin entries. Slot 9 uses the Steam Unity capitalization “Young boy”. Slot 41 stays unchanged pending a reliable match. In the three save restarts the 18 pictures match. The legacy Japanese name has 379 transient work RAM differences. A separate narrower reader cleared all three 960-frame comparisons and matched the 115 menu pictures. Carry it into the next combined test.

Anise repeats the one-person Formation recording because Mesen delivered two brightness callbacks and a state sample after the 2,250-frame stop. The check requires the exact three-line suffix, identical memory captures and a clean repeat through the stop. The short Khalid route differs from its control in 1,139 memory digests during the four English Archanoid titles. Both traces are exact prefixes of the independent paired battle recordings.

The spell run covers 125,830 brightness writes. Seven writes differ from Clove on frames 10,256 through 10,260, by at most 20 master clocks on their original blanking lines. Six follow-up recordings isolate those seven changes. Clove and the control without the battle labels agree. The first five labels alone, the additional two positions, and the controls without the new dialogue or menu layer all reproduce Anise. All other spell files checked by the suite agree with the reference.

## Reproduction

Run `python3 -B -m tools.anise_preview --stage` to rebuild the four images in memory, validate the private recordings, regenerate the reports and stage the cartridge. Staging checks the expected digest and refuses to overwrite a conflicting file. The [suite](../tools/anise_suite.py) keeps the individual capture jobs separate. Run `python3 -B -m unittest tests.test_anise tests.test_anise_menu tests.test_anise_combat tests.test_anise_peck` for focused regression checks.
