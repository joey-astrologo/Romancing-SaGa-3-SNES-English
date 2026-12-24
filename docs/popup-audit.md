# Miss and Stun in motion

[Review the original frames](../work/popup-audit.html) · [Tile records](battle-graphics.md) · [Offline checker](../tools/popup_audit.py)

Run `python3 -m tools.popup_audit` after collecting the Japanese battle regression. The checker reads completed `work/regression-*/mesen-battle` folders containing `observed.json`, both VRAM snapshots and all 19 frames. Pass a single capture directory as the argument to inspect that run alone. Outputs stay under `work/`. The [unit tests](../tests/test_popup_audit.py) exercise overlapping tiles, ambiguous placement, hidden tiles and changed pixels.

The first audit covered 37 completed sets from the same opening encounter, or 703 screenshots. At each sample the checker searches the entire 256 × 224 screen for the [ROM glyphs](../tools/battle.py) after comparing the 15 source tiles and status block to both VRAM dumps. It tries every possible drawing order. Each tile must contribute visible pixels, every exposed pixel must match the expected grayscale value and only one arrangement may fit. A front-to-back relation is recorded only if all fitting orders agree.

| Frame | Effect | Tile origins in reading order | Runs |
|---|---|---|---:|
| 11056 | Stun | (160,144) (160,136) (160,134) | 35 |
| 11056 | Stun | (158,142) (158,137) (158,136) | 2 |
| 11064 | Stun | (160,144) (168,142) (172,138) | 2 |
| 11064 | Stun | (160,144) (168,143) (174,141) | 3 |
| 11064 | Stun | (160,144) (168,144) (176,144) | 32 |
| 11072 and 11080 | Stun | (160,144) (168,144) (176,144) | 37 each |
| 12736 | Miss | (228,158) (232,155) | 33 |
| 12736 | Miss | (228,159) (230,153) | 3 |
| 12736 | Miss | (228,160) (228,152) | 1 |
| 12744, 12752 and 12760 | Miss | (228,160) (236,160) | 37 each |

**Implications for English artwork.** The pieces move separately. Overlap is consistent with ミ in front of ス and ス in front of タ in front of ン. The settled footprints are 16 × 8 and 24 × 8 pixels. Tile 11 is both the second piece of Miss and the first piece of Stun. A direct graphics replacement would have to reuse that same piece or change which tile the game draws. Check a candidate design in the moving arrangements as well as the settled row.

The eight-frame sample interval leaves the exact onset, disappearance and intermediate positions open. The [subsequent OAM trace](popup-oam.md) records hardware sprite indices, attributes and draw order on every frame through both effects. Other fights and other target positions remain untested.
