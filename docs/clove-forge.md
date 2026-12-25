# Forge messages in Clove

[Side-by-side captures](../work/clove-forge/index.html) · [Recorded results](../work/clove-forge/results.json) · [Earlier translation and storage study](nutmeg-forge.md)

Clove `d2172844cc1d7f73d056bee4b4124fe6b2eaeea78a82ce50f8576feb831e6052` and its control `67b2b6c90c4cc7445587f1c714f6b2120424515510e916fb1c580216c51986c4` include the same door dialogue and compact shop digits. Reapplying the two original forge hooks, code and text packets to the control reproduces the full image, including its checksum.

* [Preparing stock.](../work/clove-forge/trial/empty/1035.png) appears after choosing Buy with no unlocked weapon. It translates ただいま準備中です directly from the SFC. The local Steam text has no matching Japanese line.
* [Crescent Blade required.](../work/clove-forge/trial/ready/1035.png) uses Steam system 807 for the suffix. Canceling the quote leaves three blades and 5,000 aurums. [Buying one Falchion](../work/clove-forge/trial/ready/1935.png) consumes one blade and 2,000 aurums.

## Verification

The two paired Mesen visits start from a two-member save. The test supplies catalog 32, the starting wallet, material stack and stock flag. The game filters the catalog and the original controls handle quotes, cancellation, purchases and exits.

The two builds agree on 2,732 sampled states. All 20 settled captures match the expected VRAM, sprites, palette and party data. The 22 additional frames around the first appearance check each VRAM, palette and sprite byte. The four material transfers add up to 2,340 master clocks each during blanking and finish by line 232. The empty route has no additional transfers. The test suite also compares both sides to their respective Nutmeg recordings. All trace entries and corresponding binary snapshots match exactly after adding the door event.

Run `python3 -B -m unittest tests.test_clove_forge` to check the recordings. The verification entry point is `tools.clove_forge.verify()`. To generate a fresh paired report use `from tools import clove_forge as t`, then `t.replay(folder)` and `t.gallery(folder)` with a new folder. This evidence covers the tested catalog and input schedules in Mesen.
