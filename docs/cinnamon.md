# Cinnamon · the Formation heading and Pidona streets

[Before and after](../work/cinnamon/fixed/index.html) · [Inn quest](../work/pidona-inn/quest-check/index.html) · [Build and checks](../tools/cinnamon.py) · [Quest recording](../tools/pidona_inn.py) · [Tests](../tests/test_cinnamon.py)

The [private 8 MiB trial](../work/cinnamon-hardware/RS3-Cinnamon-ExHiROM.sfc) uses the corrected heading. [Progress and screenshots](../work/cinnamon/fixed/preview.html) · [FXPak Pro checklist](hardware-cinnamon.md). Cinnamon adds the [other Formation lists](redwood-formations.md), [Pidona street](pidona-street.md) and [Caldawing](redwood-caldawing.md). All three layers produce the same bytes in either order. Controls omit one change at a time.

## Corrected heading

After Equipment and Skills, the two-person heading could still be Japanese. At 5D:A369, the game read the party size and the next byte together. In the failing route those bytes were 02 and 6E. The [nine-byte repair](sequoia-formations.md) reads only the party count for comparison. It changes the visible heading on frames 2,940, 3,120 and 3,180. The route retained 2,681 state samples, 785 transfers and 4,952 brightness writes on the original lines. All ten menu recordings passed on the corrected version.

The street before and after the fix matched the two earlier 27,240-frame recordings, including the guards’ two-frame difference in accepting input. The uncorrected Cinnamon comparison also verifies the Caldawing title. Eight extra runs reproduced the moving canopy on the native action, including 27 matching graphics memory samples. The corrected image passed the [full suite](../work/cinnamon/fixed/suite.json). The [battle gallery](../work/cinnamon/fixed/bird/index.html) uses that image.

## Verified cartridge

The [tracker](../work/story-map/cinnamon/index.html) includes the controller route through events 534 and 538. It lists 349 Steam records across 123 scripts. Of 117 scripts reached by controller, 60 contain English. The special inn offer, Settings and Headbutt and Impale studies are separate.

All 12 boots, nine save writes, 27 reloads and six custom-name imports passed. The separate alias checks covered three writes, three restarts and 24 imports. The spell check retained 125,830 brightness writes and the 14 centered and 28 unchanged placements. All 360 item exit pairs agreed. The extra forest lighting checks are in [regression testing](regression.md).

Recheck with `python3 -B -m tools.cinnamon_preview --stage`. The command verifies the captures and refuses to replace a different file. The SHA-256 is `e245e2ffe25c9815d84ebae3094ef1fc60bca7581ad0deb7f496dd894e3237e0`.

## Pidona inn

The [quest study](../work/pidona-inn/quest-check/index.html) begins with the corrected cartridge. Normal controller input reaches 86B and calls 882. The usual two-person stay returns control at 29,849 on map 006. Three tests resume before the counter. They set the low nibbles for flags 33 and B7 at 7E:F483 and 7E:F4C5 for one interpreter step each. Both original values are restored before the greeting.

The extra choice in 86C is “Make it free.” in Steam 40277. The associated records are 40257, 40275, 40279 and 40928. This is a separate conversation from the shared inn offer. The original script checks funds before showing any choices, even the free option. With one aurum the party reaches 884. Both the refusal and Leave restore control at 29,229. The middle choice leads through 87E to 880. The party regains control inside room 305 at 29,991. The game sets the B7 flag to one. Preserve that flag and allow the original affordability check to run. The special conversation remains untranslated in this study.

Recheck with `PYTHONPATH=tests python3 -B -m unittest test_cinnamon test_sequoia_formations`. The uncorrected SHA starts with `d878ac64`. The fixed SHA starts with `e245e2ff`.
