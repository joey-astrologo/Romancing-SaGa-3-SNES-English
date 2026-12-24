# Feint, Bite, Shadow Weave and Knee Split

[Compare the forest actions](../work/linden-preview.html#forest) · [Source checks](../tools/action_linden.py) · [Renderer](../asm/action_linden.asm) · [Replay checks](../tools/linden_cases.py)

Linden translates the top action panel for four observed combinations of actor, name pointer and width. The game draws the name below it separately. The lower フェイ (Faye) and 地狼 (Lobo) labels still need translation. The [target selection renderer](../tools/target_grove.py) already draws both English names when choosing a target. Enemy turns use a different draw path.

| SFC source | English | Bold width | Old and new interior | Side | Actor |
| --- | --- | ---: | --- | --- | --- |
| FD:34CC フェイント | Feint | 28 px | 80 → 80 px | Left | 15A6 |
| FD:3260 牙 | Bite | 23 px | 24 → 32 px | Left | 1597 |
| FD:2CD4 影ぬい | Shadow Weave | 77 px | 48 → 80 px | Right | 156A |
| FD:2860 なぎ払い | Knee Split | 55 px | 64 → 64 px | Right | 153D |

The builder checks the SFC source bytes and both Steam languages in the matching skill table. Bite and Knee Split both have ID 16 in different tables. The renderer checks the source bank, address, draw position, actor and original width. It uses the original path for an unrecognized draw. The two wider panels reuse Birch’s border graphics. Shadow Weave also changes the right alignment offset from FF58 to FF78. Bite starts with one Japanese cell, which the game gives a minimum of three eight-pixel tiles.

## Replays

The [Mesen test](../tests/mesen/linden_actions.lua) starts from a common Aspen state before combat. Desert Lance is the starting formation. The other four trials change the formation byte at 7E:F322 before combat, then play the same inputs. No action ID or text is forced.

| Formation | First | Second | Third |
| --- | --- | --- | --- |
| Desert Lance | [Feint](../work/linden1/cases/trial/10/10980.png) | [Bite](../work/linden1/cases/trial/10/11112.png) | [Shadow Weave](../work/linden1/cases/trial/10/11340.png) |
| Wedge | Feint | Bite | [Shadow Weave](../work/linden1/cases/trial/1/11340.png) |
| Whirlwind | Feint | Bite | [Knee Split](../work/linden1/cases/trial/2/11340.png) |
| Rising Phoenix | Feint | Bite | [Shadow Weave](../work/linden1/cases/trial/3/11340.png) |
| Genbu Stance | Feint | Bite | [Knee Split](../work/linden1/cases/trial/4/11340.png) |

For each of the 15 draws the verifier reconstructs all four tile rows from the empty 2,048-byte panel and the Bold glyphs. It checks the complete panel after drawing and on return. It then compares two full 65,536-byte video-memory captures per draw with only the expected panel substituted. The menu and formation checks compare ten more video-memory pairs and ten sprite-memory pairs. Ten additional sprite pairs cover the first and third actions. The verifier also checks the visible lettering, borders, surrounding pixels, character records and draw frames.

An early dispatch changed the time at which Khalid returned from Garuda by 61 frames. Splitting the dispatch by source range restored his return at 22,693 and Julian’s at 24,944. All 15 observed forest draws start on the same master clock as Aspen. The maximum difference after painting is 190 master clocks. The return differs by less than 128 clocks and stays on the same frame. The [boss checks](../tools/linden_preview.py) separately compare frame numbers, actor addresses, panel positions and the video uploads in both assisted victories.

These observations cover the tested actors. Other users of the same techniques and different panel positions need their own evidence.
